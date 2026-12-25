# subjects.py
# The first panel: 10 subjects. The user can see it before login or register.

from tkinter import *
import style
import questions
import login
import register
import admin_login
import leaderboard
import dashboard
import quiz

card_colors = ["#3563b8", "#1e7e34", "#b85c00", "#6f42c1", "#0b7285",
               "#c2255c", "#495057", "#2b8a3e", "#a61e4d", "#5f3dc4"]


def show_subjects(root):
    if style.state["user"] is None:
        links = [["Login", lambda: login.show_login(root)],
                 ["Create Account", lambda: register.show_register(root)],
                 ["Leaderboard", lambda: leaderboard.show_leaderboard(root)],
                 ["Admin", lambda: admin_login.show_admin_login(root)]]
    else:
        links = [["Dashboard", lambda: dashboard.show_dashboard(root)],
                 ["Leaderboard", lambda: leaderboard.show_leaderboard(root)]]

    card = style.new_page(root, show_subjects, "Quiz Application", links=links)

    style.label(card, "Choose a Subject", 24, bold=True).pack(pady=(18, 2))
    style.label(card, "10 questions, 10 minutes. First choose a level, then click a subject.",
                12, soft=True).pack()

    # Level buttons
    level_frame = Frame(card, bg=style.color("card"))
    level_frame.pack(pady=12)
    level = StringVar(value=style.state["level"])

    def change_level():
        style.state["level"] = level.get()

    texts = {"easy": "Easy (1 point each)", "medium": "Medium (2 points each)",
             "hard": "Hard (3 points each)"}
    for name in questions.levels:
        Radiobutton(level_frame, text=texts[name], value=name, variable=level, command=change_level,
                    font=("Arial", 12), bg=style.color("card"), fg=style.color("text"),
                    selectcolor=style.color("card"), activebackground=style.color("card"),
                    activeforeground=style.color("text")).pack(side=LEFT, padx=12)

    # 10 subject buttons: 2 rows, 5 in each row
    grid = Frame(card, bg=style.color("card"))
    grid.pack(pady=8)
    for i in range(len(questions.subjects)):
        subject = questions.subjects[i]
        btn = Button(grid, text=f"{i + 1}\n\n{subject}", font=("Arial", 12, "bold"),
                     bg=card_colors[i], fg="white", bd=0, width=14, height=6, wraplength=130,
                     activebackground=card_colors[i], activeforeground="white", cursor="hand2",
                     command=lambda name=subject: choose_subject(root, name))
        style.add_hover(btn, card_colors[i])
        btn.grid(row=i // 5, column=i % 5, padx=6, pady=6)


def choose_subject(root, subject):
    style.state["subject"] = subject
    if style.state["user"] is None:
        # The score needs a name, so login or register comes first.
        # After that the quiz of this subject starts automatically.
        login.show_login(root)
    else:
        quiz.show_quiz(root)


if __name__ == "__main__":
    style.start(show_subjects)
