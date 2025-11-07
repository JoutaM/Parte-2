# views/dashboard_view.py
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from utils import show_error

DB_PATH = "app.db"  # ou o nome do seu arquivo de banco

class DashboardFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.create_widgets()
        self.refresh_data()

    def create_widgets(self):
        ttk.Label(self, text="Dashboard", font=("Segoe UI", 16, "bold")).pack(pady=10)

        self.lbl_clientes = ttk.Label(self, text="Total de Clientes: --", font=("Segoe UI", 12))
        self.lbl_clientes.pack(anchor="w", padx=10, pady=4)

        self.lbl_pedidos = ttk.Label(self, text="Total de Pedidos: --", font=("Segoe UI", 12))
        self.lbl_pedidos.pack(anchor="w", padx=10, pady=4)

        self.lbl_ticket = ttk.Label(self, text="Ticket Médio: R$ --", font=("Segoe UI", 12))
        self.lbl_ticket.pack(anchor="w", padx=10, pady=4)

        ttk.Button(self, text="Atualizar", command=self.refresh_data).pack(pady=10)

    def refresh_data(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()

            cur.execute("SELECT COUNT(*) FROM Clientes")
            total_clientes = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*), AVG(total) FROM Pedidos")
            total_pedidos, ticket_medio = cur.fetchone()
            conn.close()

            self.lbl_clientes.config(text=f"Total de Clientes: {total_clientes}")
            self.lbl_pedidos.config(text=f"Total de Pedidos: {total_pedidos or 0}")
            self.lbl_ticket.config(text=f"Ticket Médio: R$ {ticket_medio or 0:.2f}")

            messagebox.showinfo("Dashboard", "Dados atualizados com sucesso!")
        except Exception as e:
            show_error("Erro", str(e))
