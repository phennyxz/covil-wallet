import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, filedialog
from pathlib import Path
import threading
import queue
from wallet import generate
from signing import load_key, sign_message, sign_package
from ca import bind
from auth import login

def main():
    root = tk.Tk()
    root.title("COVIL Wallet")
    root.geometry("650x420")
    directory = Path.home()/".covil-wallet"
    selected = tk.StringVar()
    status = tk.StringVar(value="Selecione ou gere uma chave.")
    result = tk.StringVar()
    events = queue.Queue()
    buttons = []
    def refresh():
        values = sorted(p.stem for p in directory.glob("*.pem"))
        combo["values"] = values
        if selected.get() not in values:
            selected.set(values[0] if values else "")
    def create():
        password = simpledialog.askstring("Proteção", "Senha (mínimo 12 caracteres):", show="*", parent=root)
        if password is None: return
        if password != simpledialog.askstring("Proteção", "Repita a senha:", show="*", parent=root):
            messagebox.showerror("Erro","Senhas diferentes."); return
        try:
            public, _ = generate(password,directory)
            refresh()
            selected.set(public)
            status.set("Chave privada criptografada e salva.")
        except Exception as e:
            messagebox.showerror("Erro",str(e))
    def unlock():
        if selected.get() not in combo["values"]:
            messagebox.showerror("Erro","Selecione uma chave."); return None
        password = simpledialog.askstring("Desbloquear","Senha da chave:",show="*",parent=root)
        if password is None: return None
        try:
            return load_key(directory/(selected.get()+".pem"),password)
        except Exception:
            messagebox.showerror("Erro","Não foi possível desbloquear a chave.")
    def copy(value):
        root.clipboard_clear()
        root.clipboard_append(value)
    def message():
        msg = simpledialog.askstring("Assinar mensagem","Mensagem UTF-8:",parent=root)
        if msg is None: return
        key = unlock()
        if key: result.set(sign_message(key,msg))
    def package():
        source = filedialog.askopenfilename(filetypes=[("Pacotes","*.sdp *.vlg")])
        if not source: return
        destination = filedialog.asksaveasfilename(defaultextension=Path(source).suffix,initialfile=Path(source).stem+"-signed"+Path(source).suffix)
        if not destination: return
        key = unlock()
        if key:
            try:
                sign_package(key,source,destination)
                status.set("Pacote assinado: "+destination)
            except Exception as e:
                messagebox.showerror("Erro",str(e))
    def register():
        key = unlock()
        if not key: return
        for button in buttons: button.configure(state="disabled")
        combo.configure(state="disabled")
        status.set("Autentique-se no navegador.")
        def worker():
            try:
                record = bind(key,login())
                events.put("Registro confirmado: "+record["key"]["state"])
            except Exception as e:
                events.put("Registro não confirmado: "+type(e).__name__+". Verifique a configuração e o estado no CA.")
        threading.Thread(target=worker,daemon=True).start()
    def poll():
        try:
            status.set(events.get_nowait())
            for button in buttons: button.configure(state="normal")
            combo.configure(state="readonly")
        except queue.Empty: pass
        root.after(200,poll)
    ttk.Label(root,text="COVIL Wallet",font=("TkDefaultFont",20)).pack(pady=12)
    combo = ttk.Combobox(root,textvariable=selected,state="readonly",width=55)
    combo.pack(pady=8)
    for label,action in [("Gerar minhas chaves",create),("Copiar chave pública",lambda:copy(selected.get())),("Vincular ao COVIL CA",register),("Assinar mensagem",message),("Assinar pacote SDP/VLG",package)]:
        button=ttk.Button(root,text=label,command=action)
        button.pack(pady=3)
        buttons.append(button)
    ttk.Entry(root,textvariable=result,state="readonly",width=70).pack(pady=8)
    ttk.Button(root,text="Copiar assinatura",command=lambda:copy(result.get())).pack()
    ttk.Label(root,textvariable=status,wraplength=600).pack(pady=8)
    refresh()
    poll()
    root.mainloop()

if __name__ == "__main__":
    main()
