# register.py
# Create a new student account.

from tkinter import *
from tkinter import messagebox
import style
import database
import subjects
import login


def show_register(root):
    links = [["Subjects", lambda: subjects.show_subjects(root)]]
    card = style.new_page(root, show_register, "Register", 460, 500, links)

    style.label(card, "Create Account", 24, bold=True).pack(pady=(18, 2))
    login.show_chosen_subject(card)

    # Make four input boxes with a loop.
    # Only the username and the password are required.
    boxes = {}
    for name in ["Username", "Password", "Name (optional)", "Section (optional)"]:
        style.label(card, name).pack(pady=(8, 2))
        boxes[name] = style.entry(card, hide=(name == "Password"))
        boxes[name].pack(ipady=4)
    boxes["Username"].focus()

    def register():
        username = boxes["Username"].get().strip()
        name = boxes["Name (optional)"].get().strip()
        section = boxes["Section (optional)"].get().strip()
        password = boxes["Password"].get()

        if name == "":
            name = username
        if section == "":
            section = "-"

        if username == "" or password == "":
            messagebox.showerror("Error", "Write a username and a password!")
        elif not database.add_student(name, username, section, password):
            messagebox.showerror("Error", "This username is already used. Choose another one!")
        else:
            messagebox.showinfo("Success", "Account created successfully!")
            style.state["user"] = database.check_student(username, password)
            login.after_login(root)

    style.button(card, "Register", style.GREEN, register, width=20).pack(pady=(18, 8))
    style.button(card, "Back to Login", style.GRAY, lambda: login.show_login(root), width=20).pack()
    for box in boxes.values():
        box.bind("<Return>", lambda event: register())


if __name__ == "__main__":
    style.start(show_register)
