import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, filedialog
from pathlib import Path
import threading
import queue
import json
import os
import tempfile
import webbrowser
import subprocess
from verificar_pacote import verify
from wallet import generate
from signing import load_key, sign_message, sign_package
from ca import bind
from auth import login

def main():
    root = tk.Tk()
    root.title("COVIL Wallet")
    root.geometry("780x520")
    root.minsize(620,460)
    style = ttk.Style(root)
    style.configure("Action.TButton", padding=(14,18), font=("TkDefaultFont",11,"bold"))
    directory = Path.home()/".covil-wallet"
    selected = tk.StringVar()
    status = tk.StringVar(value="Selecione ou gere uma chave.")
    result = tk.StringVar()
    events = queue.Queue()
    buttons = []
    alias_file = directory / 'aliases.json'
    try:
        aliases = json.loads(alias_file.read_text(encoding='utf-8'))
        if not isinstance(aliases,dict): raise ValueError()
        aliases = {k:v for k,v in aliases.items() if isinstance(v,str)}
    except FileNotFoundError:
        aliases = {}
    except (ValueError,OSError):
        aliases = {}
        messagebox.showwarning('Aliases','Não foi possível ler os aliases locais. O arquivo será preservado até uma edição explícita.')
    labels = {}
    def current():
        return labels.get(selected.get())
    def save_alias(public, value):
        updated = dict(aliases)
        if value: updated[public] = value
        else: updated.pop(public,None)
        directory.mkdir(mode=0o700,parents=True,exist_ok=True)
        fd, name = tempfile.mkstemp(dir=directory,prefix='.aliases-')
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as stream:
                json.dump(updated,stream,ensure_ascii=False,indent=2)
            os.replace(name,alias_file)
        finally:
            Path(name).unlink(missing_ok=True)
        aliases.clear(); aliases.update(updated)
    def rename():
        public = current()
        if not public: return messagebox.showinfo('Chaves','Selecione uma chave.')
        value = simpledialog.askstring('Alias','Nome local (vazio remove):',initialvalue=aliases.get(public,''),parent=root)
        if value is None: return
        try:
            save_alias(public,value.strip()[:80]); refresh(public)
        except OSError as e: messagebox.showerror('Alias',str(e))
    def copy_public():
        public = current()
        if public: copy(public)
        else: messagebox.showinfo('Chaves','Selecione uma chave.')
    def refresh(public=None):
        public = public or current()
        labels.clear()
        for p in sorted(directory.glob('*.pem')):
            labels[(aliases.get(p.stem) or 'Sem alias')+' | '+p.stem] = p.stem
        combo['values'] = list(labels)
        selected.set(next((label for label,key in labels.items() if key==public),next(iter(labels),'')))
    def create():
        password = simpledialog.askstring("Proteção", "Senha (mínimo 12 caracteres):", show="*", parent=root)
        if password is None: return
        if password != simpledialog.askstring("Proteção", "Repita a senha:", show="*", parent=root):
            messagebox.showerror("Erro","Senhas diferentes."); return
        try:
            public, _ = generate(password,directory)
            value = simpledialog.askstring('Alias','Nome para esta chave (opcional):',parent=root)
            if value and value.strip():
                try: save_alias(public,value.strip()[:80])
                except OSError as e: messagebox.showwarning('Alias',str(e))
            refresh(public)
            status.set("Chave privada criptografada e salva.")
        except Exception as e:
            messagebox.showerror("Erro",str(e))
    def unlock():
        if not current():
            messagebox.showerror("Erro","Selecione uma chave."); return None
        password = simpledialog.askstring("Desbloquear","Senha da chave:",show="*",parent=root)
        if password is None: return None
        try:
            return load_key(directory/(current()+".pem"),password)
        except Exception:
            messagebox.showerror("Erro","Não foi possível desbloquear a chave.")
    def copy(value):
        root.clipboard_clear()
        root.clipboard_append(value)
    def message():
        msg = simpledialog.askstring("Assinar mensagem","Mensagem UTF-8:",parent=root)
        if msg is None: return
        key = unlock()
        if key:
            result.set(sign_message(key,msg))
            win = tk.Toplevel(root); win.title("Assinatura de mensagem"); win.geometry("650x150")
            ttk.Entry(win,textvariable=result,state="readonly").pack(fill="x",padx=16,pady=20)
            ttk.Button(win,text="Copiar assinatura",command=lambda:copy(result.get())).pack()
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
    def verify_package():
        source = filedialog.askopenfilename(filetypes=[("Pacotes","*.sdp *.vlg")])
        if not source: return
        win = tk.Toplevel(root); win.title("Verificação de pacote"); win.geometry("700x380")
        ttk.Label(win,text=Path(source).name,font=("TkDefaultFont",13,"bold")).pack(pady=12)
        output = tk.Text(win,wrap="word",height=12,state="disabled")
        output.pack(fill="both",expand=True,padx=16,pady=8)
        ttk.Label(win,text="Assinatura válida não certifica a segurança do conteúdo.").pack(pady=8)
        ttk.Button(win,text="Fechar",command=win.destroy).pack(pady=8)
        reports = queue.Queue()
        def worker():
            try:
                ok = verify(source,reports.put)
                reports.put("Resultado: verificações aprovadas." if ok else "Resultado: há ressalvas ou chave não ativa.")
            except Exception as e:
                reports.put("Verificação não concluída: "+type(e).__name__+" — "+str(e))
            finally: reports.put(None)
        def update():
            if not win.winfo_exists(): return
            while True:
                try: line = reports.get_nowait()
                except queue.Empty: break
                if line is None: return
                output.configure(state="normal"); output.insert("end",line+"\n"); output.configure(state="disabled"); output.see("end")
            win.after(100,update)
        threading.Thread(target=worker,daemon=True).start()
        update()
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
    def maintenance_script(name):
        base = Path.home()/".local/share/covil-wallet-app/source"
        if Path(__file__).resolve().parent != base.resolve():
            messagebox.showinfo("Instalação","Esta função é destinada à instalação gerenciada. Use os scripts no terminal para uma cópia de desenvolvimento.")
            return None
        script = base/name
        if not script.is_file():
            messagebox.showerror("Instalação","Script de manutenção não encontrado.")
            return None
        return script
    def maintenance(script, args, remove=False):
        for button in buttons: button.configure(state="disabled")
        combo.configure(state="disabled")
        status.set("Manutenção em andamento...")
        win = tk.Toplevel(root); win.title("Manutenção COVIL Wallet"); win.geometry("700x400")
        win.protocol("WM_DELETE_WINDOW",lambda:None)
        root.protocol("WM_DELETE_WINDOW",lambda:None)
        output = tk.Text(win,wrap="word"); output.pack(fill="both",expand=True,padx=12,pady=12)
        output.configure(state="disabled")
        reports = queue.Queue()
        def worker():
            try:
                with subprocess.Popen(["bash",str(script),*args],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace",cwd=str(Path.home())) as proc:
                    for line in proc.stdout: reports.put(line)
                    reports.put(proc.wait())
            except Exception as e:
                reports.put(str(e)+"\n"); reports.put(1)
        def update():
            while True:
                try: item = reports.get_nowait()
                except queue.Empty: break
                if isinstance(item,int):
                    if item==0 and remove:
                        messagebox.showinfo("Desinstalação","Aplicativo removido.",parent=win); root.destroy(); return
                    root.protocol("WM_DELETE_WINDOW",root.destroy)
                    win.protocol("WM_DELETE_WINDOW",win.destroy)
                    ttk.Button(win,text="Fechar",command=win.destroy).pack(pady=8)
                    for button in buttons: button.configure(state="normal")
                    combo.configure(state="readonly")
                    status.set("Atualização concluída. Feche e reabra a carteira." if item==0 else "Manutenção falhou. Consulte o relatório.")
                    return
                output.configure(state="normal"); output.insert("end",item); output.configure(state="disabled"); output.see("end")
            win.after(100,update)
        threading.Thread(target=worker,daemon=True).start()
        update()
    def upgrade():
        script=maintenance_script("install.sh")
        if script and messagebox.askyesno("Atualizar","Atualizar pela branch main do GitHub? As chaves serão preservadas. Se forem necessárias dependências do sistema, use o terminal.",parent=root):
            maintenance(script,[])
    def uninstall():
        script=maintenance_script("uninstall.sh")
        if not script: return
        win=tk.Toplevel(root); win.title("Desinstalar COVIL Wallet"); win.transient(root); win.grab_set()
        choice=tk.StringVar(value="keep")
        ttk.Label(win,text="O aplicativo e o ambiente Python serão removidos.",padding=12).pack()
        ttk.Radiobutton(win,text="Manter chaves e configurações (recomendado)",variable=choice,value="keep").pack(anchor="w",padx=12,pady=6)
        ttk.Radiobutton(win,text="Apagar chaves, aliases e configurações locais",variable=choice,value="delete").pack(anchor="w",padx=12,pady=6)
        ttk.Label(win,text="A exclusão não revoga chaves no COVIL CA.",padding=12).pack()
        def confirm():
            args=["--keep-keys"]
            if choice.get()=="delete":
                value=simpledialog.askstring("Exclusão irreversível","Sem backup, perderá as chaves privadas. Digite APAGAR para confirmar:",parent=win)
                if value!="APAGAR": return
                args=["--delete-keys","APAGAR"]
            win.destroy(); maintenance(script,args,remove=True)
        ttk.Button(win,text="Desinstalar",command=confirm).pack(pady=6)
        ttk.Button(win,text="Cancelar",command=win.destroy).pack(pady=6)
    header = ttk.Frame(root,padding=16); header.pack(fill="x")
    ttk.Label(header,text="COVIL Wallet",font=("TkDefaultFont",22,"bold")).pack(anchor="w")
    ttk.Label(header,text="Custódia local • Assinatura digital • Verificação").pack(anchor="w")
    ttk.Label(header,text="Chave selecionada").pack(anchor="w",pady=(12,3))
    combo = ttk.Combobox(header,textvariable=selected,state="readonly")
    combo.pack(fill="x")
    tabs = ttk.Notebook(root); tabs.pack(fill="both",expand=True,padx=16,pady=4)
    ops = ttk.Frame(tabs,padding=16); keys = ttk.Frame(tabs,padding=16); authority = ttk.Frame(tabs,padding=16)
    tabs.add(ops,text="Operações"); tabs.add(keys,text="Minhas chaves"); tabs.add(authority,text="COVIL CA")
    settings = ttk.Frame(tabs,padding=16); tabs.add(settings,text="Configurações")
    def actions(frame, items, columns=2):
        for col in range(columns): frame.columnconfigure(col,weight=1,uniform="actions")
        for i,(label,action) in enumerate(items):
            button=ttk.Button(frame,text=label,command=action,style="Action.TButton")
            button.grid(row=i//columns,column=i%columns,sticky="ew",padx=5,pady=5)
            buttons.append(button)
    actions(ops,[("Assinar pacote SDP/VLG",package),("Verificar pacote SDP/VLG",verify_package),("Assinar mensagem",message)])
    actions(keys,[("Gerar nova chave",create),("Editar alias",rename),("Copiar chave pública",copy_public)])
    ttk.Label(keys,text="Aliases são locais. As chaves privadas permanecem criptografadas.",wraplength=550).grid(row=2,column=0,columnspan=2,sticky="w",pady=12)
    actions(authority,[("Abrir portal COVIL CA",lambda:webbrowser.open("https://covilca--covil-ca.us-east4.hosted.app")),("Copiar chave pública",copy_public),("Vincular (experimental)",register)])
    ttk.Label(authority,text="Use o portal para cadastro manual. O vínculo automático ainda requer configuração OAuth/Firebase.",wraplength=550).grid(row=2,column=0,columnspan=2,sticky="w",pady=12)
    actions(settings,[("Atualizar aplicativo",upgrade),("Desinstalar aplicativo",uninstall)])
    ttk.Label(settings,text="A atualização preserva as chaves. A desinstalação permite escolher se deseja mantê-las.",wraplength=550).grid(row=2,column=0,columnspan=2,sticky="w",pady=12)
    ttk.Separator(root).pack(fill="x")
    ttk.Label(root,textvariable=status,wraplength=720,padding=12).pack(fill="x")
    refresh()
    poll()
    root.mainloop()

if __name__ == "__main__":
    main()
