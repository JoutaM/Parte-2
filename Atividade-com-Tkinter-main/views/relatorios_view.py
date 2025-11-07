# views/relatorios_view.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from utils import show_error, today_iso

DB_PATH = "app.db"

class RelatoriosFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.create_widgets()

    def create_widgets(self):
        ttk.Label(self, text="Relatórios de Pedidos", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=4, pady=10)

        ttk.Label(self, text="Data Inicial (YYYY-MM-DD):").grid(row=1, column=0, sticky="w")
        self.entry_inicio = ttk.Entry(self)
        self.entry_inicio.grid(row=1, column=1, sticky="w", padx=5)

        ttk.Label(self, text="Data Final (YYYY-MM-DD):").grid(row=2, column=0, sticky="w")
        self.entry_fim = ttk.Entry(self)
        self.entry_fim.grid(row=2, column=1, sticky="w", padx=5)

        ttk.Label(self, text="Cliente (ID):").grid(row=3, column=0, sticky="w")
        self.cmb_cliente = ttk.Combobox(self, values=self.get_clientes_ids())
        self.cmb_cliente.grid(row=3, column=1, sticky="w", padx=5)

        ttk.Button(self, text="Filtrar", command=self.filtrar).grid(row=4, column=0, pady=10)
        ttk.Button(self, text="Exportar CSV", command=self.exportar_csv).grid(row=4, column=1, pady=10)
        ttk.Button(self, text="Exportar PDF", command=self.exportar_pdf).grid(row=4, column=2, pady=10)

        # Tabela
        self.tree = ttk.Treeview(self, columns=("id", "cliente_id", "data", "total"), show="headings", height=15)
        self.tree.heading("id", text="ID Pedido")
        self.tree.heading("cliente_id", text="Cliente")
        self.tree.heading("data", text="Data")
        self.tree.heading("total", text="Total (R$)")
        self.tree.grid(row=5, column=0, columnspan=4, sticky="nsew", pady=5)
        self.grid_rowconfigure(5, weight=1)
        self.grid_columnconfigure(3, weight=1)

    def get_clientes_ids(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT id FROM Clientes")
            ids = [str(r[0]) for r in cur.fetchall()]
            conn.close()
            return ids
        except Exception:
            return []

    def filtrar(self):
        inicio = self.entry_inicio.get().strip()
        fim = self.entry_fim.get().strip()
        cliente = self.cmb_cliente.get().strip()

        query = "SELECT id, cliente_id, data, total FROM Pedidos WHERE 1=1"
        params = []

        if inicio:
            query += " AND date(data) >= date(?)"
            params.append(inicio)
        if fim:
            query += " AND date(data) <= date(?)"
            params.append(fim)
        if cliente:
            query += " AND cliente_id = ?"
            params.append(int(cliente))

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(query, params)
            rows = cur.fetchall()
            conn.close()

            for i in self.tree.get_children():
                self.tree.delete(i)

            for row in rows:
                self.tree.insert("", "end", values=row)

            messagebox.showinfo("Relatórios", f"{len(rows)} pedidos encontrados.")
        except Exception as e:
            show_error("Erro ao filtrar", str(e))

    def exportar_csv(self):
        try:
            rows = [self.tree.item(i)["values"] for i in self.tree.get_children()]
            if not rows:
                messagebox.showinfo("Exportar CSV", "Nenhum pedido para exportar.")
                return

            path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
            if not path:
                return

            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID Pedido", "Cliente", "Data", "Total"])
                writer.writerows(rows)

            messagebox.showinfo("Exportar CSV", f"Arquivo salvo em {path}")
        except Exception as e:
            show_error("Erro", str(e))

    def exportar_pdf(self):
        try:
            rows = [self.tree.item(i)["values"] for i in self.tree.get_children()]
            if not rows:
                messagebox.showinfo("Exportar PDF", "Nenhum pedido para exportar.")
                return

            path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
            if not path:
                return

            c = canvas.Canvas(path, pagesize=letter)
            c.setFont("Helvetica-Bold", 14)
            c.drawString(40, 750, "Relatório de Pedidos")
            c.setFont("Helvetica", 10)
            y = 720
            for row in rows:
                linha = f"Pedido {row[0]} | Cliente {row[1]} | Data {row[2]} | Total R$ {row[3]:.2f}"
                c.drawString(40, y, linha)
                y -= 15
                if y < 50:
                    c.showPage()
                    y = 750
            c.save()

            messagebox.showinfo("Exportar PDF", f"PDF salvo em {path}")
        except Exception as e:
            show_error("Erro", str(e))
