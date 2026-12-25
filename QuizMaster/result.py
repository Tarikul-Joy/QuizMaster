# result.py
# The page after submit: score, merit position and all the correct answers.

from tkinter import *
import style
import database
import quiz as quiz_page
import subjects
import dashboard
import leaderboard
import certificate


def show_result(root, quiz):
    def draw(root):
        show_result(root, quiz)

    links = [["Dashboard", lambda: dashboard.show_dashboard(root)],
             ["New Quiz", lambda: subjects.show_subjects(root)]]
    card = style.new_page(root, draw, "Result", links=links)

    correct = quiz_page.count_correct(quiz)
    total = len(quiz["questions"])
    score = correct * database.points[quiz["level"]]
    full_score = total * database.points[quiz["level"]]

    title = f"You got {correct} out of {total}!"
    if quiz["time_over"]:
        title = f"Time is over! You got {correct} out of {total}."
    style.label(card, title, 22, bold=True).pack(pady=(14, 2))

    if correct >= total * 0.8:
        medal = "Gold Medal - Excellent!"
    elif correct >= total * 0.5:
        medal = "Silver Medal - Good job!"
    else:
        medal = "Bronze Medal - Keep practicing!"
    text = f"Score: {score}/{full_score}     "
    text += f"Time: {database.show_time(quiz['seconds'])}     {medal}"
    style.label(card, text, 13, bold=True).pack(pady=2)

    # The merit list counts only the best result of each student
    position = database.get_position(style.state["user"]["rollno"], quiz["subject"])
    if position > 0:
        students = len(database.get_merit_list(quiz["subject"]))
        style.label(card, f"Your position in {quiz['subject']}: {position} of {students} (your best result counts)",
                    12, soft=True).pack(pady=2)

    # Buttons
    row = Frame(card, bg=style.color("card"))
    row.pack(pady=8)
    style.button(row, "Merit List", style.GREEN,
                 lambda: leaderboard.show_leaderboard(root, quiz["subject"])).pack(side=LEFT, padx=6)
    if correct >= total * 0.5 and "result_id" in quiz:
        style.button(row, "Get Certificate", style.PURPLE,
                     lambda: certificate.make_certificate(quiz["result_id"])).pack(side=LEFT, padx=6)

    def try_again():
        style.state["subject"] = quiz["subject"]
        style.state["level"] = quiz["level"]
        quiz_page.show_quiz(root)

    style.button(row, "Try Again", style.BLUE, try_again).pack(side=LEFT, padx=6)

    show_answers(card, quiz)


def show_answers(card, quiz):
    # A text box with a scrollbar shows all the answers
    frame = Frame(card, bg=style.color("card"))
    frame.pack(fill=BOTH, expand=True, padx=24, pady=(2, 18))
    scrollbar = Scrollbar(frame)
    scrollbar.pack(side=RIGHT, fill=Y)
    box = Text(frame, font=("Arial", 12), bg=style.color("box"), fg=style.color("text"),
               relief=FLAT, wrap=WORD, padx=16, pady=10, yscrollcommand=scrollbar.set)
    box.pack(fill=BOTH, expand=True)
    scrollbar.config(command=box.yview)

    green = "#1e7e34"
    red = "#c82333"
    if style.state["mode"] == "dark":
        green = "#69db7c"
        red = "#ff8787"
    box.tag_config("question", font=("Arial", 12, "bold"))
    box.tag_config("right", foreground=green)
    box.tag_config("wrong", foreground=red)

    for i in range(len(quiz["questions"])):
        question = quiz["questions"][i]
        answer = quiz["answers"][i]
        box.insert(END, f"{i + 1}. {question['question']}\n", "question")
        if quiz_page.is_correct(quiz, i):
            box.insert(END, f"    Your answer: {question['answer']}  (Correct)\n\n", "right")
        else:
            if answer == -1:
                box.insert(END, "    Your answer: Not answered\n", "wrong")
            else:
                box.insert(END, f"    Your answer: {question['options'][answer]}  (Wrong)\n", "wrong")
            box.insert(END, f"    Correct answer: {question['answer']}\n\n", "right")
    box.config(state=DISABLED)


if __name__ == "__main__":
    # Running this file alone shows an example result (it is not saved)
    style.state["user"] = database.get_demo_student()
    example = {"subject": "Python", "level": "easy", "seconds": 125, "time_over": False,
               "questions": database.get_quiz_questions("Python", "easy"),
               "answers": [0, 1, 2, 3, 0, 1, 2, 3, 0, -1]}
    style.start(lambda root: show_result(root, example))
