# login.py
# Student login page.

from tkinter import *
from tkinter import messagebox
import style
import database
import subjects
import register
import dashboard
import quiz


def show_login(root):
    links = [["Subjects", lambda: subjects.show_subjects(root)]]
    card = style.new_page(root, show_login, "Login", 460, 430, links)

    style.label(card, "Student Login", 24, bold=True).pack(pady=(26, 4))
    show_chosen_subject(card)

    style.label(card, "Username").pack(pady=(14, 2))
    name_box = style.entry(card)
    name_box.pack(ipady=4)
    name_box.focus()

    style.label(card, "Password").pack(pady=(12, 2))
    password_box = style.entry(card, hide=True)
    password_box.pack(ipady=4)

    # Show or hide the password
    show = IntVar()

    def show_password():
        if show.get() == 1:
            password_box.config(show="")
        else:
            password_box.config(show="*")

    Checkbutton(card, text="Show password", variable=show, command=show_password,
                font=("Arial", 10), bg=style.color("card"), fg=style.color("text"),
                selectcolor=style.color("card"), activebackground=style.color("card"),
                activeforeground=style.color("text")).pack(pady=4)

    def login():
        user = database.check_student(name_box.get().strip(), password_box.get())
        if user is None:
            messagebox.showerror("Error", "Wrong username or password!")
        else:
            style.state["user"] = user
            after_login(root)

    style.button(card, "Login", style.BLUE, login, width=20).pack(pady=(8, 8))
    style.button(card, "Don't have an account?", style.GRAY,
                 lambda: register.show_register(root), width=20).pack()
    password_box.bind("<Return>", lambda event: login())


def show_chosen_subject(card):
    # Tells the user which quiz will start after login
    if style.state["subject"] is not None:
        text = f"Then your {style.state['subject']} quiz ({style.state['level']}) will start"
        style.label(card, text, 11, soft=True).pack()


def after_login(root):
    # If a subject was already chosen, start its quiz. If not, open the dashboard.
    if style.state["subject"] is None:
        dashboard.show_dashboard(root)
    else:
        quiz.show_quiz(root)


if __name__ == "__main__":
    style.start(show_login)
