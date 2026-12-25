# my_profile.py
# Extra feature 1: the profile page with quiz history and password change.

from tkinter import *
from tkinter import messagebox
import style
import database
import dashboard
import certificate


def show_profile(root):
    user = style.state["user"]
    card = style.new_page(root, show_profile, "My Profile",
                          links=[["Dashboard", lambda: dashboard.show_dashboard(root)]])

    style.label(card, user["name"], 20, bold=True, wrap=800).pack(pady=(14, 0))
    style.label(card, f"Username: {user['rollno']}     Section: {user['section']}", 12, soft=True).pack()

    # Quiz history
    rows = database.fetchall("""SELECT id, date, subject, difficulty, correct, total, score, seconds
                                FROM results WHERE rollno = ? ORDER BY id DESC""", (user["rollno"],))
    tree = style.table(card, ["No.", "Date", "Subject", "Level", "Correct", "Score", "Time"],
                       [60, 180, 170, 90, 90, 80, 80], height=8)
    for row in rows:
        tree.insert("", END, values=(row[0], row[1], row[2], row[3], f"{row[4]} of {row[5]}",
                                     row[6], database.show_time(row[7])))

    def get_certificate():
        if len(tree.selection()) == 0:
            messagebox.showinfo("Certificate", "Click a quiz in the table first.")
            return
        result_id = tree.item(tree.selection()[0])["values"][0]
        certificate.make_certificate(result_id)

    style.button(card, "Certificate of Selected Quiz", style.PURPLE, get_certificate).pack(pady=4)

    # Change password
    style.label(card, "Change Password", 13, bold=True).pack(pady=(10, 4))
    form = Frame(card, bg=style.color("card"))
    form.pack()
    style.label(form, "Old:").pack(side=LEFT, padx=4)
    old_box = style.entry(form, 16, hide=True)
    old_box.pack(side=LEFT, ipady=3)
    style.label(form, "New:").pack(side=LEFT, padx=(12, 4))
    new_box = style.entry(form, 16, hide=True)
    new_box.pack(side=LEFT, ipady=3)

    def change_password():
        if database.check_student(user["rollno"], old_box.get()) is None:
            messagebox.showerror("Error", "The old password is wrong!")
        elif new_box.get() == "":
            messagebox.showerror("Error", "Write a new password!")
        else:
            database.execute("UPDATE students SET password = ? WHERE rollno = ?",
                             (database.hash_password(new_box.get()), user["rollno"]))
            old_box.delete(0, END)
            new_box.delete(0, END)
            messagebox.showinfo("Success", "Password changed!")

    style.button(form, "Change", style.BLUE, change_password, size=11).pack(side=LEFT, padx=12)


if __name__ == "__main__":
    style.state["user"] = database.get_demo_student()
    style.start(show_profile)
