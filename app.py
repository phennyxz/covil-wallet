import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from pathlib import Path
from wallet import generate

def main():
    root = tk.Tk()
    root.title("COVIL Wallet")
    root.geometry("560x260")
    public = tk.StringVar()
    status = tk.StringVar(value="Gere suas chaves sem precisar de uma conta.")
    def create():
        password = simpledialog.askstring("Proteger chave", "Crie uma senha (mínimo 12 caracteres):", show="*", parent=root)
        if password is None:
            return
        confirm = simpledialog.askstring("Confirmar senha", "Repita a senha:", show="*", parent=root)
        if password != confirm:
            messagebox.showerror("Erro", "As senhas não coincidem.")
            return
        try:
            value, path = generate(password, Path.home() / ".covil-wallet")
        except Exception as exc:
            messagebox.showerror("Erro", str(exc))
            return
        public.set(value)
        status.set("Chave privada criptografada e salva em " + str(path.parent))
    def copy():
        if public.get():
            root.clipboard_clear()
            root.clipboard_append(public.get())
    ttk.Label(root, text="COVIL Wallet", font=("TkDefaultFont", 20)).pack(pady=15)
    ttk.Button(root, text="Gerar minhas chaves", command=create).pack(pady=8)
    ttk.Entry(root, textvariable=public, state="readonly", width=48).pack(pady=8)
    ttk.Button(root, text="Copiar chave pública", command=copy).pack()
    ttk.Label(root, textvariable=status, wraplength=500).pack(pady=12)
    root.mainloop()

if __name__ == "__main__":
    main()
