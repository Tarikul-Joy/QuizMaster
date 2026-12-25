# leaderboard.py
# Merit List  = the position of every student (best result of each subject)
# All Results = every quiz that was saved in the database

from tkinter import *
import style
import database
import questions
import subjects
import dashboard

views = ["Merit List", "All Results"]


def show_leaderboard(root, subject=None):
    if subject is not None:
        style.state["board_subject"] = subject
        style.state["board_view"] = "Merit List"

    def close():
        if style.state["user"] is None:
            subjects.show_subjects(root)
        else:
            dashboard.show_dashboard(root)

    card = style.new_page(root, show_leaderboard, "Leaderboard", 920, 510)
    style.label(card, "Leaderboard", 24, bold=True).pack(pady=(12, 4))
    style.button(card, "Close", style.GRAY, close, width=12).pack(side=BOTTOM, pady=(4, 12))
    show_board(card)


def show_board(parent):
    # The menus and the table. The admin panel uses this function too.
    row = Frame(parent, bg=style.color("card"))
    row.pack(pady=4)
    subject = StringVar(value=style.state["board_subject"])
    view = StringVar(value=style.state["board_view"])
    style.label(row, "Subject:").pack(side=LEFT, padx=6)
    subject_menu = style.dropdown(row, ["All Subjects"] + questions.subjects, subject)
    subject_menu.pack(side=LEFT)
    style.label(row, "Show:").pack(side=LEFT, padx=(16, 6))
    view_menu = style.dropdown(row, views, view, 12)
    view_menu.pack(side=LEFT)

    table_frame = Frame(parent, bg=style.color("card"))
    table_frame.pack()

    def load(event=None):
        style.state["board_subject"] = subject.get()
        style.state["board_view"] = view.get()
        for widget in table_frame.winfo_children():
            widget.destroy()
        if view.get() == "Merit List":
            merit_table(table_frame, subject.get())
        else:
            results_table(table_frame, subject.get())

    subject_menu.bind("<<ComboboxSelected>>", load)
    view_menu.bind("<<ComboboxSelected>>", load)
    load()


def my_tag(username):
    # The rows of the logged in student are yellow
    user = style.state["user"]
    if user is not None and user["rollno"] == username:
        return "me"
    return ""


def merit_table(parent, subject):
    tree = style.table(parent, ["Position", "Username", "Name", "Section", "Score", "Time"],
                       [90, 170, 240, 110, 90, 90])
    position = 1
    for student in database.get_merit_list(subject):
        tree.insert("", END, tags=(my_tag(student[0]),),
                    values=(position, student[0], student[1], student[2],
                            student[3], database.show_time(student[4])))
        position += 1
    style.label(parent, "The best result in each subject is counted. If two scores are equal, less time is first.",
                11, soft=True).pack()


def results_table(parent, subject):
    tree = style.table(parent, ["Username", "Name", "Subject", "Level", "Correct", "Score", "Time", "Date"],
                       [115, 150, 150, 75, 80, 60, 65, 165])
    count = 0
    for row in database.get_all_results(subject):
        tree.insert("", END, tags=(my_tag(row[0]),),
                    values=(row[0], row[1], row[2], row[3], f"{row[4]} of {row[5]}",
                            row[6], database.show_time(row[7]), row[8]))
        count += 1
    style.label(parent, f"Quizzes saved: {count}. The newest is first.", 11, soft=True).pack()


if __name__ == "__main__":
    style.start(show_leaderboard)
