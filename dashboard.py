# dashboard.py
# The home page of a student after login.

from tkinter import *
import style
import database
import subjects
import leaderboard
import my_profile
import practice


def show_dashboard(root):
    user = style.state["user"]
    card = style.new_page(root, show_dashboard, "Dashboard",
                          links=[["Logout", lambda: logout(root)]])

    style.label(card, "Welcome, " + user["name"], 22, bold=True, wrap=800).pack(pady=(20, 2))
    style.label(card, f"Username: {user['rollno']}     Section: {user['section']}", 12, soft=True).pack()

    # Three small boxes with numbers
    quizzes = database.fetchone("SELECT COUNT(*) FROM results WHERE rollno = ?", (user["rollno"],))[0]
    wrong = len(database.get_mistake_questions(user["rollno"]))
    position = database.get_position(user["rollno"])
    if position == 0:
        position = "-"

    row = Frame(card, bg=style.color("card"))
    row.pack(pady=16)
    for item in [["Quizzes taken", quizzes], ["Merit position", position], ["Questions to practice", wrong]]:
        box = Frame(row, bg=style.color("box"), width=220, height=80)
        box.pack_propagate(False)
        box.pack(side=LEFT, padx=10)
        style.label(box, item[1], 22, bold=True).pack(pady=(8, 0))
        style.label(box, item[0], 11, soft=True).pack()

    # Menu buttons
    menu = Frame(card, bg=style.color("card"))
    menu.pack(pady=4)
    style.button(menu, "Start a Quiz", style.BLUE,
                 lambda: subjects.show_subjects(root), width=24).grid(row=0, column=0, padx=8, pady=6)
    style.button(menu, "Leaderboard", style.GREEN,
                 lambda: leaderboard.show_leaderboard(root), width=24).grid(row=0, column=1, padx=8, pady=6)
    style.button(menu, "My Profile and History", style.PURPLE,
                 lambda: my_profile.show_profile(root), width=24).grid(row=1, column=0, padx=8, pady=6)
    style.button(menu, "Practice Wrong Questions", style.ORANGE,
                 lambda: practice.show_practice(root), width=24).grid(row=1, column=1, padx=8, pady=6)

    # Notice board (the admin writes the notices)
    style.label(card, "Notice Board", 14, bold=True).pack(pady=(12, 4))
    board = Frame(card, bg=style.color("box"))
    board.pack(fill=BOTH, expand=True, padx=40, pady=(0, 16))
    notices = database.fetchall("SELECT message, date FROM notices ORDER BY id DESC LIMIT 2")
    if len(notices) == 0:
        style.label(board, "No notice yet.", 11, soft=True).pack(pady=10)
    for notice in notices:
        style.label(board, f"{notice[1]}:  {notice[0]}", 11, wrap=740).pack(anchor=W, padx=12, pady=4)


def logout(root):
    style.state["user"] = None
    style.state["subject"] = None
    subjects.show_subjects(root)


if __name__ == "__main__":
    style.state["user"] = database.get_demo_student()
    style.start(show_dashboard)
