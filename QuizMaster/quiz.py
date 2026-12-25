# quiz.py
# The quiz window: 10 MCQ questions, 5 on each page, 10 minutes.
# The quiz is submitted automatically when the time is over.

from tkinter import *
from tkinter import messagebox
import time
import style
import database
import subjects
import result

QUIZ_SECONDS = 10 * 60     # 10 minutes
PAGE_SIZE = 5              # questions on one page


def show_quiz(root):
    subject = style.state["subject"]
    level = style.state["level"]
    question_list = database.get_quiz_questions(subject, level)
    style.state["subject"] = None      # the choice is used now

    if len(question_list) == 0:
        messagebox.showinfo("No questions", "There are no questions here yet. Choose another one.")
        subjects.show_subjects(root)
        return

    # Everything about this quiz is kept in one dictionary
    quiz = {
        "subject": subject,
        "level": level,
        "questions": question_list,
        "answers": [-1] * len(question_list),     # -1 means not answered
        "start": time.time(),
        "finished": False,
        "time_over": False
    }
    total = len(question_list)

    # No dark mode button here, because the page must not restart during a quiz
    card = style.new_page(root, None, f"{subject} Quiz ({level})", 920, 520)

    # Page number and timer
    header = Frame(card, bg=style.color("card"))
    header.pack(fill=X, padx=24, pady=(8, 2))
    page_label = style.label(header, "", 13, bold=True)
    page_label.pack(side=LEFT)
    timer_label = style.label(header, "", 15, bold=True)
    timer_label.pack(side=RIGHT)

    # The buttons stay at the bottom of the page
    bottom = Frame(card, bg=style.color("card"))
    bottom.pack(side=BOTTOM, fill=X, padx=24, pady=(2, 10))

    # The questions of one page are drawn inside this frame
    question_frame = Frame(card, bg=style.color("card"))
    question_frame.pack(fill=BOTH, expand=True, padx=24)

    def show_page(first):
        # first is 0 for questions 1-5, and 5 for questions 6-10
        for widget in question_frame.winfo_children() + bottom.winfo_children():
            widget.destroy()

        last = min(first + PAGE_SIZE, total)
        page_label.config(text=f"Questions {first + 1} to {last} of {total}")
        for i in range(first, last):
            show_question(question_frame, quiz, i)

        if first > 0:
            style.button(bottom, "Previous", style.GRAY,
                         lambda: show_page(first - PAGE_SIZE), width=12).pack(side=LEFT)
        if last < total:
            style.button(bottom, "Next", style.BLUE,
                         lambda: show_page(last), width=12).pack(side=RIGHT)
        else:
            style.button(bottom, "Submit", style.GREEN, ask_submit, width=12).pack(side=RIGHT)

    def ask_submit():
        empty = quiz["answers"].count(-1)
        text = "Do you want to submit the quiz?"
        if empty > 0:
            text = f"Questions not answered: {empty}\n" + text
        if messagebox.askyesno("Submit", text):
            finish()

    def finish():
        # The time can end while the submit question is open,
        # so check that the quiz is not submitted two times
        if quiz["finished"]:
            return
        quiz["finished"] = True
        quiz["seconds"] = min(int(time.time() - quiz["start"]), QUIZ_SECONDS)
        save_quiz(quiz)
        result.show_result(root, quiz)

    def update_timer():
        if quiz["finished"]:
            return
        left = QUIZ_SECONDS - int(time.time() - quiz["start"])
        if left <= 0:
            quiz["time_over"] = True
            finish()
            return
        timer_label.config(text="Time: " + database.show_time(left))
        if left <= 60:
            timer_label.config(fg=style.RED)      # last minute
        root.after(500, update_timer)

    show_page(0)
    update_timer()


def show_question(parent, quiz, i):
    # Draws one MCQ: the question and its options A, B, C, D
    question = quiz["questions"][i]
    box = Frame(parent, bg=style.color("card"))
    box.pack(fill=X, pady=(8, 0))
    box.columnconfigure(0, weight=1, uniform="half")
    box.columnconfigure(1, weight=1, uniform="half")
    style.label(box, f"{i + 1}. {question['question']}", 13, bold=True,
                wrap=850).grid(row=0, column=0, columnspan=2, sticky=W)

    selected = IntVar(value=quiz["answers"][i])

    def save_answer():
        quiz["answers"][i] = selected.get()

    # Two options in each row
    letters = ["A", "B", "C", "D"]
    for n in range(4):
        option = Radiobutton(box, text=f"{letters[n]})  {question['options'][n]}",
                             variable=selected, value=n, command=save_answer,
                             font=("Arial", 12), bg=style.color("card"), fg=style.color("text"),
                             selectcolor=style.color("card"), activebackground=style.color("box"),
                             activeforeground=style.color("text"), anchor=W, justify=LEFT,
                             wraplength=390, padx=6, pady=1, bd=0, highlightthickness=0)
        option.grid(row=1 + n // 2, column=n % 2, sticky=EW, padx=(14, 0))


def count_correct(quiz):
    correct = 0
    for i in range(len(quiz["questions"])):
        if is_correct(quiz, i):
            correct += 1
    return correct


def is_correct(quiz, i):
    question = quiz["questions"][i]
    answer = quiz["answers"][i]
    return answer != -1 and question["options"][answer] == question["answer"]


def save_quiz(quiz):
    rollno = style.state["user"]["rollno"]
    quiz["result_id"] = database.save_result(rollno, quiz["subject"], quiz["level"], count_correct(quiz),
                                             len(quiz["questions"]), quiz["seconds"])
    # Remember the wrong questions for the practice page
    for i in range(len(quiz["questions"])):
        if not is_correct(quiz, i):
            database.add_mistake(rollno, quiz["questions"][i]["id"])


if __name__ == "__main__":
    # Running this file alone starts a Python quiz with the demo student
    style.state["user"] = database.get_demo_student()
    style.state["subject"] = "Python"
    style.start(show_quiz)
