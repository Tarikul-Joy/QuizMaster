# admin_login.py
# Login page of the admin. First account: admin / admin123

from tkinter import *
from tkinter import messagebox
import style
import database
import subjects
import admin


def show_admin_login(root):
    links = [["Subjects", lambda: subjects.show_subjects(root)]]
    card = style.new_page(root, show_admin_login, "Admin Login", 460, 360, links)

    style.label(card, "Admin Login", 24, bold=True).pack(pady=(30, 8))
    style.label(card, "Username").pack(pady=(12, 2))
    name_box = style.entry(card)
    name_box.pack(ipady=4)
    name_box.focus()
    style.label(card, "Password").pack(pady=(12, 2))
    password_box = style.entry(card, hide=True)
    password_box.pack(ipady=4)

    def login():
        username = name_box.get().strip()
        if database.check_admin(username, password_box.get()):
            admin.show_admin(root, username)
        else:
            messagebox.showerror("Error", "Wrong username or password!")

    style.button(card, "Login", style.PURPLE, login, width=20).pack(pady=24)
    password_box.bind("<Return>", lambda event: login())


if __name__ == "__main__":
    style.start(show_admin_login)
