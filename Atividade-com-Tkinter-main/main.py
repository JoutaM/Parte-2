# main.py
import tkinter as tk
from tkinter import ttk, messagebox
from db import init_db
from views.clientes_view import ClientesFrame
from views.pedidos_view import PedidosListFrame
from views.dashboard_view import DashboardFrame
from views.relatorios_view import RelatoriosFrame


def main():
    # Inicializa o banco de dados
    init_db()

    root = tk.Tk()
    root.title("Sistema de Clientes e Pedidos - Fase 2")
    root.geometry("1000x650")

    # =======================
    # MENU PRINCIPAL
    # =======================
    menubar = tk.Menu(root)
    root.config(menu=menubar)

    def sair():
        if messagebox.askokcancel("Sair", "Deseja realmente sair?"):
            root.destroy()

    menu_app = tk.Menu(menubar, tearoff=0)
    menu_app.add_command(label="Clientes", command=lambda: nb.select(0))
    menu_app.add_command(label="Pedidos", command=lambda: nb.select(1))
    menu_app.add_command(label="Dashboard", command=lambda: nb.select(2))
    menu_app.add_command(label="Relatórios", command=lambda: nb.select(3))
    menu_app.add_separator()
    menu_app.add_command(label="Sair", command=sair)
    menubar.add_cascade(label="Menu", menu=menu_app)

    # =======================
    # ABAS (NOTEBOOK)
    # =======================
    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True)

    clientes_tab = ClientesFrame(nb)
    pedidos_tab = PedidosListFrame(nb)
    dashboard_tab = DashboardFrame(nb)
    relatorios_tab = RelatoriosFrame(nb)

    nb.add(clientes_tab, text="Clientes")
    nb.add(pedidos_tab, text="Pedidos")
    nb.add(dashboard_tab, text="Dashboard")
    nb.add(relatorios_tab, text="Relatórios")

    # =======================
    # TEMA CLARO/ESCURO
    # =======================
    style = ttk.Style()
    theme_state = {"dark": False}

    def alternar_tema():
        if theme_state["dark"]:
            style.theme_use("default")
            root.configure(bg="#f0f0f0")
            theme_state["dark"] = False
        else:
            style.theme_use("clam")
            root.configure(bg="#2b2b2b")
            theme_state["dark"] = True

    view_menu = tk.Menu(menubar, tearoff=0)
    view_menu.add_command(label="Alternar tema claro/escuro", command=alternar_tema)
    menubar.add_cascade(label="Visual", menu=view_menu)

    # =======================
    # BLOQUEIO DE FECHAMENTO
    # =======================
    def ao_fechar():
        if messagebox.askokcancel("Sair", "Tem certeza que deseja sair do sistema?"):
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", ao_fechar)

    root.mainloop()


if __name__ == "__main__":
    main()
