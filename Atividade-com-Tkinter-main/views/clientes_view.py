# views/clientes_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from db import list_clients, create_client, update_client, delete_client, get_client
from utils import is_valid_email, is_valid_phone, show_error, show_info, ask_yes_no


class ClienteForm(tk.Toplevel):
    def __init__(self, master, client=None, on_saved=None):
        super().__init__(master)
        self.title("Cliente")
        self.transient(master)
        self.client = client
        self.on_saved = on_saved
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self._build()
        if client:
            self._load_client()

    def _build(self):
        pad = dict(padx=8, pady=6)
        frm = ttk.Frame(self)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Nome:").grid(row=0, column=0, sticky="w", **pad)
        self.nome_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.nome_var, width=40).grid(row=0, column=1, **pad)

        ttk.Label(frm, text="Email:").grid(row=1, column=0, sticky="w", **pad)
        self.email_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.email_var, width=40).grid(row=1, column=1, **pad)

        ttk.Label(frm, text="Telefone:").grid(row=2, column=0, sticky="w", **pad)
        self.tel_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.tel_var, width=20).grid(row=2, column=1, sticky="w", **pad)

        btnf = ttk.Frame(frm)
        btnf.grid(row=3, column=1, sticky="e", **pad)
        ttk.Button(btnf, text="Salvar", command=self._on_save).grid(row=0, column=0, padx=4)
        ttk.Button(btnf, text="Cancelar", command=self.destroy).grid(row=0, column=1, padx=4)

    def _load_client(self):
        self.nome_var.set(self.client["nome"])
        self.email_var.set(self.client["email"] or "")
        self.tel_var.set(self.client["telefone"] or "")

    def _on_save(self):
        nome = self.nome_var.get().strip()
        email = self.email_var.get().strip()
        tel = self.tel_var.get().strip()
        if not nome:
            show_error("Validação", "Nome é obrigatório.")
            return
        if email and not is_valid_email(email):
            show_error("Validação", "Email inválido.")
            return
        if tel and not is_valid_phone(tel):
            show_error("Validação", "Telefone inválido (8-15 dígitos).")
            return
        try:
            if self.client:
                update_client(self.client["id"], nome, email, tel)
            else:
                create_client(nome, email, tel)
            if self.on_saved:
                self.on_saved()
            self.destroy()
        except Exception as e:
            show_error("Salvar", f"Erro ao salvar cliente:\n{e}")


class ClientesFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build()

    def _build(self):
        pad = dict(padx=6, pady=6)
        top = ttk.Frame(self)
        top.pack(fill="x", pady=6)
        self.search_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.search_var).pack(side="left", padx=6)
        ttk.Button(top, text="Buscar", command=self._load).pack(side="left")
        ttk.Button(top, text="Novo", command=self._novo).pack(side="left", padx=6)
        ttk.Button(top, text="Editar", command=self._editar).pack(side="left", padx=6)
        ttk.Button(top, text="Excluir", command=self._excluir).pack(side="left", padx=6)

        columns = ("id", "nome", "email", "telefone")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=12)
        for c, h in [("id", "ID"), ("nome", "Nome"), ("email", "Email"), ("telefone", "Telefone")]:
            self.tree.heading(c, text=h)
            self.tree.column(c, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=6, pady=6)

        self._load()

    def _load(self):
        q = self.search_var.get().strip() or None
        rows = list_clients(search=q)
        for r in self.tree.get_children():
            self.tree.delete(r)
        for r in rows:
            self.tree.insert("", "end", iid=str(r["id"]), values=(r["id"], r["nome"], r["email"] or "", r["telefone"] or ""))

    def _novo(self):
        ClienteForm(self.winfo_toplevel(), on_saved=self._load)

    def _editar(self):
        sel = self.tree.selection()
        if not sel:
            show_error("Editar", "Selecione um cliente.")
            return
        client_id = int(sel[0])
        client = get_client(client_id)
        ClienteForm(self.winfo_toplevel(), client=client, on_saved=self._load)

    def _excluir(self):
        sel = self.tree.selection()
        if not sel:
            show_error("Excluir", "Selecione um cliente.")
            return
        client_id = int(sel[0])
        if not ask_yes_no("Excluir", "Confirma exclusão do cliente?"):
            return
        try:
            delete_client(client_id)
            show_info("Excluir", "Cliente excluído.")
            self._load()
        except Exception as e:
            show_error("Excluir", f"Erro ao excluir: {e}")
