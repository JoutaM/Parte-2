# views/pedidos_view.py
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox, simpledialog, filedialog
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import List, Tuple
import csv

from db import list_clients, create_order, list_orders, get_order_items, delete_order
from utils import is_valid_phone, is_valid_email, show_info, show_error, ask_yes_no, today_iso


class PedidoForm(tk.Toplevel):
    def __init__(self, master, on_saved_callback=None):
        super().__init__(master)
        self.title("Novo Pedido")
        self.transient(master)
        self.on_saved_callback = on_saved_callback
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._unsaved = False

        self.clients = list_clients()
        self.items: List[Tuple[str, int, float]] = []

        self._build_ui()
        self.grab_set()
        self.focus_force()

    def _build_ui(self):
        pad = dict(padx=8, pady=6)
        frm = ttk.Frame(self)
        frm.pack(fill="both", expand=True)

        # cliente combobox
        ttk.Label(frm, text="Cliente:").grid(row=0, column=0, sticky="w", **pad)
        self.client_var = tk.StringVar()
        self.client_cb = ttk.Combobox(frm, textvariable=self.client_var, state="readonly", width=40)
        self.client_map = {}  # "Name (id)" -> id
        values = []
        for c in self.clients:
            label = f"{c['nome']} (id:{c['id']})"
            values.append(label)
            self.client_map[label] = c["id"]
        self.client_cb['values'] = values
        if values:
            self.client_cb.current(0)
        self.client_cb.grid(row=0, column=1, sticky="w", **pad)

        # date
        ttk.Label(frm, text="Data (YYYY-MM-DD):").grid(row=1, column=0, sticky="w", **pad)
        self.date_var = tk.StringVar(value=today_iso())
        self.date_entry = ttk.Entry(frm, textvariable=self.date_var)
        self.date_entry.grid(row=1, column=1, sticky="w", **pad)

        # items Treeview
        ttk.Label(frm, text="Itens:").grid(row=2, column=0, sticky="nw", **pad)
        self.tree = ttk.Treeview(frm, columns=("produto", "quantidade", "preco", "subtotal"), show="headings", height=8)
        for col, txt in [("produto", "Produto"), ("quantidade", "Qtd"), ("preco", "Preço unit."), ("subtotal", "Subtotal")]:
            self.tree.heading(col, text=txt)
            self.tree.column(col, anchor="center")
        self.tree.grid(row=2, column=1, sticky="nsew", **pad)

        # item buttons
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=3, column=1, sticky="w", **pad)
        ttk.Button(btn_frame, text="Adicionar item", command=self._add_item).grid(row=0, column=0, padx=4)
        ttk.Button(btn_frame, text="Remover item", command=self._remove_item).grid(row=0, column=1, padx=4)

        # total
        ttk.Label(frm, text="Total:").grid(row=4, column=0, sticky="e", **pad)
        self.total_var = tk.StringVar(value="0.00")
        ttk.Label(frm, textvariable=self.total_var, font=("TkDefaultFont", 10, "bold")).grid(row=4, column=1, sticky="w", **pad)

        # actions
        action_frame = ttk.Frame(frm)
        action_frame.grid(row=5, column=1, sticky="e", **pad)
        ttk.Button(action_frame, text="Salvar", command=self._on_save).grid(row=0, column=0, padx=4)
        ttk.Button(action_frame, text="Cancelar", command=self._on_cancel).grid(row=0, column=1, padx=4)

        # allow resizing of treeview
        frm.rowconfigure(2, weight=1)
        frm.columnconfigure(1, weight=1)

    def _add_item(self):
        dialog = AddItemDialog(self)
        self.wait_window(dialog)
        if dialog.result:
            produto, quantidade, preco = dialog.result
            self.items.append((produto, quantidade, preco))
            self._refresh_items()
            self._unsaved = True

    def _remove_item(self):
        sel = self.tree.selection()
        if not sel:
            show_error("Remover item", "Selecione um item para remover.")
            return
        idx = int(sel[0])
        del self.items[idx]
        self._refresh_items()
        self._unsaved = True

    def _refresh_items(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        total = 0.0
        for i, (prod, qtd, preco) in enumerate(self.items):
            subtotal = qtd * preco
            self.tree.insert("", "end", iid=str(i), values=(prod, str(qtd), f"{preco:.2f}", f"{subtotal:.2f}"))
            total += subtotal
        self.total_var.set(f"{total:.2f}")

    def _validate(self) -> bool:
        if not self.client_var.get():
            show_error("Validação", "Selecione um cliente.")
            return False
        try:
            datetime.fromisoformat(self.date_var.get())
        except Exception:
            show_error("Validação", "Data inválida. Use o formato YYYY-MM-DD.")
            return False
        if len(self.items) == 0:
            show_error("Validação", "Adicione ao menos um item ao pedido.")
            return False
        return True

    def _on_save(self):
        if not self._validate():
            return
        cliente_label = self.client_var.get()
        cliente_id = self.client_map[cliente_label]
        data_iso = self.date_var.get()
        try:
            pedido_id = create_order(cliente_id, data_iso, self.items)
            show_info("Sucesso", f"Pedido criado (id={pedido_id}).")
            self._unsaved = False
            if self.on_saved_callback:
                self.on_saved_callback()
            self.destroy()
        except Exception as e:
            show_error("Erro", f"Não foi possível salvar o pedido:\n{e}")

    def _on_cancel(self):
        if self._unsaved and not ask_yes_no("Cancelar", "Existem alterações não salvas. Tem certeza que deseja cancelar?"):
            return
        self.destroy()

    def _on_close(self):
        self._on_cancel()


class AddItemDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Adicionar Item")
        self.transient(master)
        self.result = None
        self._build()

    def _build(self):
        pad = dict(padx=8, pady=6)
        frm = ttk.Frame(self)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Produto:").grid(row=0, column=0, sticky="w", **pad)
        self.prod_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.prod_var, width=40).grid(row=0, column=1, **pad)

        ttk.Label(frm, text="Quantidade:").grid(row=1, column=0, sticky="w", **pad)
        self.qtd_var = tk.StringVar(value="1")
        ttk.Entry(frm, textvariable=self.qtd_var).grid(row=1, column=1, sticky="w", **pad)

        ttk.Label(frm, text="Preço unit.:").grid(row=2, column=0, sticky="w", **pad)
        self.price_var = tk.StringVar(value="0.00")
        ttk.Entry(frm, textvariable=self.price_var).grid(row=2, column=1, sticky="w", **pad)

        btnf = ttk.Frame(frm)
        btnf.grid(row=3, column=1, sticky="e", **pad)
        ttk.Button(btnf, text="Adicionar", command=self._on_add).grid(row=0, column=0, padx=4)
        ttk.Button(btnf, text="Cancelar", command=self.destroy).grid(row=0, column=1, padx=4)

    def _on_add(self):
        prod = self.prod_var.get().strip()
        if not prod:
            messagebox.showerror("Validação", "Produto obrigatório.")
            return
        try:
            qtd = int(self.qtd_var.get())
            if qtd <= 0:
                raise ValueError()
        except Exception:
            messagebox.showerror("Validação", "Quantidade inválida.")
            return
        try:
            preco = float(self.price_var.get())
            if preco < 0:
                raise ValueError()
        except Exception:
            messagebox.showerror("Validação", "Preço inválido.")
            return
        self.result = (prod, qtd, preco)
        self.destroy()


class PedidosListFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build()

    def _build(self):
        pad = dict(padx=6, pady=6)

        top = ttk.Frame(self)
        top.pack(fill="x", pady=6)
        ttk.Button(top, text="Novo Pedido", command=self._novo_pedido).pack(side="left")
        ttk.Button(top, text="Exportar selecionado (CSV)", command=self._export_selected).pack(side="left", padx=6)
        ttk.Button(top, text="Excluir Pedido", command=self._delete_selected).pack(side="left", padx=6)

        # date filter
        ttk.Label(top, text="Filtrar data de:").pack(side="left", padx=(12, 2))
        self.df_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.df_var, width=12).pack(side="left")
        ttk.Label(top, text="até").pack(side="left", padx=2)
        self.dt_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.dt_var, width=12).pack(side="left")
        ttk.Button(top, text="Aplicar filtro", command=self._load).pack(side="left", padx=6)
        ttk.Button(top, text="Limpar filtro", command=self._clear_filter).pack(side="left")

        # treeview
        columns = ("id", "cliente", "data", "total")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=12)
        for c, h in [("id", "ID"), ("cliente", "Cliente"), ("data", "Data"), ("total", "Total")]:
            self.tree.heading(c, text=h)
            self.tree.column(c, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=6, pady=6)
        self.tree.bind("<Double-1>", lambda e: self._open_selected())

        self._load()

    def _novo_pedido(self):
        def after_save():
            self._load()
        f = PedidoForm(self.winfo_toplevel(), on_saved_callback=after_save)

    def _load(self):
        date_from = self.df_var.get().strip() or None
        date_to = self.dt_var.get().strip() or None
        try:
            rows = list_orders(date_from=date_from, date_to=date_to)
        except Exception as e:
            show_error("Erro", f"Falha ao carregar pedidos:\n{e}")
            return
        for r in self.tree.get_children():
            self.tree.delete(r)
        for r in rows:
            self.tree.insert("", "end", iid=str(r["id"]), values=(r["id"], r["cliente_nome"], r["data"], f"{r['total']:.2f}"))

    def _clear_filter(self):
        self.df_var.set("")
        self.dt_var.set("")
        self._load()

    def _open_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        pedido_id = int(sel[0])
        items = get_order_items(pedido_id)
        # simple viewer
        s = f"Itens do pedido {pedido_id}:\n"
        for it in items:
            s += f"- {it['produto']} x{it['quantidade']} @ {it['preco_unit']:.2f} = {it['quantidade']*it['preco_unit']:.2f}\n"
        messagebox.showinfo("Itens", s)

    def _export_selected(self):
        sel = self.tree.selection()
        if not sel:
            show_error("Export", "Selecione um pedido para exportar.")
            return
        pedido_id = int(sel[0])
        items = get_order_items(pedido_id)
        if not items:
            show_error("Export", "Pedido sem itens.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
                                            title="Salvar pedido como CSV", initialfile=f"pedido_{pedido_id}.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["pedido_id", pedido_id])
                writer.writerow(["produto", "quantidade", "preco_unit", "subtotal"])
                for it in items:
                    writer.writerow([it["produto"], it["quantidade"], f"{it['preco_unit']:.2f}", f"{it['quantidade']*it['preco_unit']:.2f}"])
            show_info("Export", f"Pedido {pedido_id} exportado para {path}")
        except Exception as e:
            show_error("Export", f"Erro ao exportar: {e}")

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            show_error("Excluir", "Selecione um pedido para excluir.")
            return
        pedido_id = int(sel[0])
        if not ask_yes_no("Excluir", f"Tem certeza que deseja excluir o pedido {pedido_id}?"):
            return
        try:
            delete_order(pedido_id)
            show_info("Excluir", "Pedido excluído.")
            self._load()
        except Exception as e:
            show_error("Excluir", f"Erro ao excluir: {e}")
