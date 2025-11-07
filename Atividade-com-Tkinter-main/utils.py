# utils.py
import re
from tkinter import messagebox
import logging
from datetime import date

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def is_valid_email(email: str) -> bool:
    # simples: contains @ and .
    if not email:
        return True  # allow empty email in this app, but could require
    pattern = r"^[^@]+@[^@]+\.[^@]+$"
    return re.match(pattern, email) is not None


def is_valid_phone(phone: str) -> bool:
    digits = re.sub(r"\D", "", phone or "")
    return 8 <= len(digits) <= 15


def show_error(title: str, message: str):
    messagebox.showerror(title, message)


def show_info(title: str, message: str):
    messagebox.showinfo(title, message)


def ask_yes_no(title: str, message: str) -> bool:
    return messagebox.askyesno(title, message)


def today_iso() -> str:
    return date.today().isoformat()
