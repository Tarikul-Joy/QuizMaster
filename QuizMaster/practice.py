# practice.py
# Extra feature 2: practice the questions that were wrong before.
# There is no timer and no score. A correct answer removes the question from the list.

from tkinter import *
import style
import database
import dashboard


def show_practice(root):
    user = style.state["user"]
    question_list = database.get_mistake_questions(user["rollno"])

    card = style.new_page(root, show_practice, "Practice Wrong Questions",
                          links=[["Dashboard", lambda: dashboard.show_dashboard(root)]])

    if len(question_list) == 0:
        style.label(card, "Nothing to practice!", 22, bold=True).pack(pady=(150, 8))
        style.label(card, "Questions you answer wrong in a quiz will come here.", 13, soft=True).pack()
        return

    question = question_list[0]
    style.label(card, f"{len(question_list)} questions left to practice", 12, soft=True).pack(pady=(24, 10))
    style.label(card, question["question"], 17, bold=True, wrap=780).pack(anchor=W, padx=40, pady=(0, 16))

    selected = IntVar(value=-1)
    for i in range(4):
        Radiobutton(card, text=question["options"][i], variable=selected, value=i,
                    font=("Arial", 14), bg=style.color("card"), fg=style.color("text"),
                    selectcolor=style.color("card"), activebackground=style.color("box"),
                    activeforeground=style.color("text"), anchor=W, justify=LEFT, wraplength=720,
                    padx=10, pady=6).pack(fill=X, padx=50, pady=3)

    message = style.label(card, "", 14, bold=True, wrap=780)
    message.pack(pady=12)

    def check_answer():
        if selected.get() == -1:
            message.config(text="Choose an answer first.")
            return
        if question["options"][selected.get()] == question["answer"]:
            database.remove_mistake(user["rollno"], question["id"])
            message.config(text="Correct! This question is removed from your list.")
        else:
            message.config(text="Wrong. The correct answer is: " + question["answer"])
        check_button.config(state=DISABLED)

    row = Frame(card, bg=style.color("card"))
    row.pack()
    check_button = style.button(row, "Check Answer", style.GREEN, check_answer, width=14)
    check_button.pack(side=LEFT, padx=8)
    style.button(row, "Next Question", style.BLUE, lambda: show_practice(root), width=14).pack(side=LEFT, padx=8)


if __name__ == "__main__":
    style.state["user"] = database.get_demo_student()
    style.start(show_practice)
