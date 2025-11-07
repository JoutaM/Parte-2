# db.py
import sqlite3
from contextlib import closing
from typing import List, Tuple, Optional
import logging
from datetime import datetime

DB_PATH = "app.db"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def get_connection():
    conn = sqlite3.connect(DB_PATH, isolation_level=None)  # autocommit off when using BEGIN
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    sql = """
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT,
        telefone TEXT
    );
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        data TEXT NOT NULL,
        total REAL NOT NULL,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER NOT NULL,
        produto TEXT NOT NULL,
        quantidade INTEGER NOT NULL,
        preco_unit REAL NOT NULL,
        FOREIGN KEY(pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE
    );
    """
    conn = get_connection()
    with conn:
        conn.executescript(sql)
    logging.info("Database initialized at %s", DB_PATH)


# ---------- Clientes ----------
def list_clients(search: Optional[str] = None) -> List[sqlite3.Row]:
    conn = get_connection()
    cur = conn.cursor()
    if search:
        q = f"%{search}%"
        cur.execute("SELECT * FROM clientes WHERE nome LIKE ? OR email LIKE ? ORDER BY nome", (q, q))
    else:
        cur.execute("SELECT * FROM clientes ORDER BY nome")
    rows = cur.fetchall()
    conn.close()
    return rows


def get_client(client_id: int) -> Optional[sqlite3.Row]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clientes WHERE id = ?", (client_id,))
    row = cur.fetchone()
    conn.close()
    return row


def create_client(nome: str, email: str, telefone: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    with conn:
        cur.execute("INSERT INTO clientes (nome, email, telefone) VALUES (?, ?, ?)", (nome, email, telefone))
        client_id = cur.lastrowid
    conn.close()
    logging.info("Created client %s (id=%s)", nome, client_id)
    return client_id


def update_client(client_id: int, nome: str, email: str, telefone: str) -> None:
    conn = get_connection()
    with conn:
        conn.execute("UPDATE clientes SET nome=?, email=?, telefone=? WHERE id=?", (nome, email, telefone, client_id))
    conn.close()
    logging.info("Updated client id=%s", client_id)


def delete_client(client_id: int) -> None:
    conn = get_connection()
    with conn:
        conn.execute("DELETE FROM clientes WHERE id=?", (client_id,))
    conn.close()
    logging.info("Deleted client id=%s", client_id)


# ---------- Pedidos (orders) ----------
def list_orders(date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[sqlite3.Row]:
    conn = get_connection()
    cur = conn.cursor()
    if date_from and date_to:
        cur.execute("""
            SELECT p.*, c.nome as cliente_nome
            FROM pedidos p
            JOIN clientes c ON p.cliente_id = c.id
            WHERE date(p.data) BETWEEN date(?) AND date(?)
            ORDER BY p.data DESC
        """, (date_from, date_to))
    else:
        cur.execute("""
            SELECT p.*, c.nome as cliente_nome
            FROM pedidos p
            JOIN clientes c ON p.cliente_id = c.id
            ORDER BY p.data DESC
        """)
    rows = cur.fetchall()
    conn.close()
    return rows


def get_order_items(pedido_id: int) -> List[sqlite3.Row]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM itens_pedido WHERE pedido_id = ? ORDER BY id", (pedido_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def create_order(cliente_id: int, data_iso: str, items: List[Tuple[str, int, float]]) -> int:
    """
    items: list of tuples (produto, quantidade, preco_unit)
    Returns new pedido id.
    Uses transaction: inserts into pedidos and itens_pedido.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        conn.execute("BEGIN")
        total = sum(qty * price for (_, qty, price) in items)
        cur.execute("INSERT INTO pedidos (cliente_id, data, total) VALUES (?, ?, ?)", (cliente_id, data_iso, total))
        pedido_id = cur.lastrowid
        for produto, quantidade, preco in items:
            cur.execute("INSERT INTO itens_pedido (pedido_id, produto, quantidade, preco_unit) VALUES (?, ?, ?, ?)",
                        (pedido_id, produto, quantidade, preco))
        conn.commit()
        logging.info("Created order %s for client %s (total=%.2f)", pedido_id, cliente_id, total)
        return pedido_id
    except Exception as e:
        conn.rollback()
        logging.exception("Failed to create order: %s", e)
        raise
    finally:
        conn.close()


def delete_order(pedido_id: int) -> None:
    conn = get_connection()
    with conn:
        conn.execute("DELETE FROM pedidos WHERE id=?", (pedido_id,))
    conn.close()
    logging.info("Deleted order id=%s", pedido_id)
