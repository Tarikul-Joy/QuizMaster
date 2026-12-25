# admin.py
# The admin panel. Each tab is made by its own function.

from tkinter import *
from tkinter import ttk, messagebox, filedialog
import csv
import style
import database
import questions
import subjects
import leaderboard
import admin_login


def show_admin(root, username):
    def draw(root):
        show_admin(root, username)

    card = style.new_page(root, draw, "Admin Panel", 920, 510,
                          links=[["Logout", lambda: subjects.show_subjects(root)]])

    look = ttk.Style()
    look.theme_use("clam")
    look.configure("TNotebook", background=style.color("card"))
    look.configure("TNotebook.Tab", font=("Arial", 11, "bold"), padding=(12, 6))

    tabs = ttk.Notebook(card)
    tabs.pack(fill=BOTH, expand=True)

    pages = {}
    for name in ["Overview", "Questions", "Students", "Leaderboard", "Notices", "Password"]:
        pages[name] = Frame(tabs, bg=style.color("card"))
        tabs.add(pages[name], text=name)

    overview_tab(pages["Overview"])
    questions_tab(pages["Questions"])
    students_tab(pages["Students"])
    leaderboard_tab(pages["Leaderboard"])
    notices_tab(pages["Notices"])
    password_tab(pages["Password"], username)

    # When a tab is opened, load its newest data
    def tab_changed(event):
        name = tabs.tab(tabs.select(), "text")
        if name in ["Overview", "Students", "Leaderboard"]:
            for widget in pages[name].winfo_children():
                widget.destroy()
        if name == "Overview":
            overview_tab(pages[name])
        elif name == "Students":
            students_tab(pages[name])
        elif name == "Leaderboard":
            leaderboard_tab(pages[name])

    tabs.bind("<<NotebookTabChanged>>", tab_changed)


# ---------- Tab 1: Overview ----------

def overview_tab(page):
    style.label(page, "Overview", 20, bold=True).pack(pady=(14, 8))
    row = Frame(page, bg=style.color("card"))
    row.pack()
    for item in [["Students", "students"], ["Questions", "questions"], ["Quizzes taken", "results"]]:
        box = Frame(row, bg=style.color("box"), width=200, height=78)
        box.pack_propagate(False)
        box.pack(side=LEFT, padx=10)
        count = database.fetchone("SELECT COUNT(*) FROM " + item[1])[0]
        style.label(box, count, 22, bold=True).pack(pady=(8, 0))
        style.label(box, item[0], 11, soft=True).pack()

    tree = style.table(page, ["Subject", "Questions", "Quizzes taken", "Average correct"],
                       [220, 130, 150, 160])
    for subject in questions.subjects:
        count = database.fetchone("SELECT COUNT(*) FROM questions WHERE subject = ?", (subject,))[0]
        row = database.fetchone("SELECT COUNT(*), SUM(correct), SUM(total) FROM results WHERE subject = ?",
                                (subject,))
        average = "-"
        if row[0] > 0:
            average = f"{row[1] * 100 // row[2]}%"
        tree.insert("", END, values=(subject, count, row[0], average))


# ---------- Tab 2: See and delete questions ----------

def questions_tab(page):
    row = Frame(page, bg=style.color("card"))
    row.pack(pady=(12, 0))
    subject = StringVar(value=questions.subjects[0])
    level = StringVar(value="easy")
    style.label(row, "Subject:").pack(side=LEFT, padx=6)
    subject_menu = style.dropdown(row, questions.subjects, subject)
    subject_menu.pack(side=LEFT)
    style.label(row, "Level:").pack(side=LEFT, padx=(16, 6))
    level_menu = style.dropdown(row, questions.levels, level, 10)
    level_menu.pack(side=LEFT)

    tree = style.table(page, ["ID", "Question", "Correct answer"], [60, 560, 230], height=11)
    tree.column("Question", anchor=W)

    def load(event=None):
        tree.delete(*tree.get_children())
        rows = database.fetchall("""SELECT id, question, op1, op2, op3, op4, correct FROM questions
                                    WHERE subject = ? AND difficulty = ? ORDER BY id""",
                                 (subject.get(), level.get()))
        for row in rows:
            tree.insert("", END, values=(row[0], row[1], row[1 + row[6]]))

    def selected_id():
        if len(tree.selection()) == 0:
            messagebox.showinfo("Questions", "Click a question in the table first.")
            return None
        return tree.item(tree.selection()[0])["values"][0]

    def delete():
        question_id = selected_id()
        if question_id is None:
            return
        left = len(tree.get_children()) - 1
        text = f"Delete this question?\nThis subject and level will have {left} questions."
        if left < 10:
            text += "\nA quiz needs 10, so the quiz will be shorter."
        if messagebox.askyesno("Delete", text):
            database.execute("DELETE FROM questions WHERE id = ?", (question_id,))
            database.execute("DELETE FROM mistakes WHERE question_id = ?", (question_id,))
            load()

    buttons = Frame(page, bg=style.color("card"))
    buttons.pack(pady=8)
    style.button(buttons, "Delete Selected", style.RED, delete).pack(side=LEFT, padx=8)

    subject_menu.bind("<<ComboboxSelected>>", load)
    level_menu.bind("<<ComboboxSelected>>", load)
    load()


# ---------- Tab 3: Students ----------

def students_tab(page):
    style.label(page, "All Students", 18, bold=True).pack(pady=(12, 2))
    tree = style.table(page, ["Username", "Name", "Section", "Quizzes", "Total score"],
                       [150, 280, 120, 110, 120], height=11)

    # The total score is the same as the leaderboard score
    scores = {}
    for student in database.get_merit_list():
        scores[student[0]] = student[3]

    # The username is also the row id (iid), so a name like 007 keeps its zeros
    student_rows = []
    for row in database.fetchall("SELECT rollno, name, section FROM students ORDER BY rollno"):
        count = database.fetchone("SELECT COUNT(*) FROM results WHERE rollno = ?", (row[0],))[0]
        values = [row[0], row[1], row[2], count, scores.get(row[0], 0)]
        student_rows.append(values)
        tree.insert("", END, iid=row[0], values=values)

    def save_csv():
        file_name = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="students.csv",
                                                 filetypes=[("Excel CSV file", "*.csv")])
        if file_name == "":
            return
        try:
            with open(file_name, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["Username", "Name", "Section", "Quizzes", "Total score"])
                writer.writerows(student_rows)
            messagebox.showinfo("Success", "File saved!")
        except OSError:
            messagebox.showerror("Error", "Could not save. Close the file in Excel and try again.")

    def delete():
        if len(tree.selection()) == 0:
            messagebox.showinfo("Students", "Click a student in the table first.")
            return
        rollno = tree.selection()[0]
        if messagebox.askyesno("Delete", f"Delete student {rollno} and all results?"):
            database.delete_student(rollno)
            tree.delete(rollno)
            for values in student_rows:
                if values[0] == rollno:
                    student_rows.remove(values)
                    break

    row = Frame(page, bg=style.color("card"))
    row.pack(pady=6)
    style.button(row, "Save as Excel (CSV)", style.GREEN, save_csv).pack(side=LEFT, padx=8)
    style.button(row, "Delete Selected", style.RED, delete).pack(side=LEFT, padx=8)


# ---------- Tab 4: Leaderboard ----------

def leaderboard_tab(page):
    style.label(page, "Full Leaderboard", 18, bold=True).pack(pady=(12, 4))
    leaderboard.show_board(page)


# ---------- Tab 5: Notices ----------

def notices_tab(page):
    style.label(page, "Notice Board", 18, bold=True).pack(pady=(12, 4))
    style.label(page, "Students see the last 2 notices on their dashboard.", 11, soft=True).pack()
    row = Frame(page, bg=style.color("card"))
    row.pack(pady=8)
    box = style.entry(row, 60)
    box.pack(side=LEFT, ipady=4, padx=8)

    tree = style.table(page, ["ID", "Date", "Notice"], [50, 180, 600], height=9)
    tree.column("Notice", anchor=W)

    def load():
        tree.delete(*tree.get_children())
        for notice in database.fetchall("SELECT id, date, message FROM notices ORDER BY id DESC"):
            tree.insert("", END, values=notice)

    def add():
        message = box.get().strip()
        if message == "":
            messagebox.showerror("Error", "Write a notice first!")
        elif len(message) > 150:
            messagebox.showerror("Error", "A notice can have at most 150 characters!")
        else:
            database.execute("INSERT INTO notices (message, date) VALUES (?, ?)", (message, database.today()))
            box.delete(0, END)
            load()

    def delete():
        if len(tree.selection()) == 0:
            messagebox.showinfo("Notices", "Click a notice in the table first.")
            return
        notice_id = tree.item(tree.selection()[0])["values"][0]
        database.execute("DELETE FROM notices WHERE id = ?", (notice_id,))
        load()

    style.button(row, "Post Notice", style.GREEN, add).pack(side=LEFT)
    style.button(page, "Delete Selected", style.RED, delete).pack(pady=6)
    load()


# ---------- Tab 6: Admin password ----------

def password_tab(page, username):
    style.label(page, "Change Admin Password", 18, bold=True).pack(pady=(40, 12))
    style.label(page, "Old password").pack(pady=(6, 2))
    old_box = style.entry(page, hide=True)
    old_box.pack(ipady=4)
    style.label(page, "New password").pack(pady=(10, 2))
    new_box = style.entry(page, hide=True)
    new_box.pack(ipady=4)

    def change():
        if not database.check_admin(username, old_box.get()):
            messagebox.showerror("Error", "The old password is wrong!")
        elif len(new_box.get()) < 4:
            messagebox.showerror("Error", "Password must have at least 4 characters!")
        else:
            database.execute("UPDATE admins SET password = ? WHERE username = ?",
                             (database.hash_password(new_box.get()), username))
            old_box.delete(0, END)
            new_box.delete(0, END)
            messagebox.showinfo("Success", "Password changed!")

    style.button(page, "Change Password", style.BLUE, change).pack(pady=20)


if __name__ == "__main__":
    # The admin panel always needs a login
    style.start(admin_login.show_admin_login)
