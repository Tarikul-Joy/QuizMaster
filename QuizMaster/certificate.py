# certificate.py
# Extra feature 3: makes a certificate and opens it in the browser.
# From the browser you can print it or save it as PDF (Ctrl + P).

from tkinter import messagebox
import html
import os
import pathlib
import webbrowser
import database
import style


def make_certificate(result_id):
    row = database.fetchone("""SELECT name, students.rollno, section, subject, difficulty, correct, total, date
                               FROM results INNER JOIN students ON results.rollno = students.rollno
                               WHERE results.id = ?""", (result_id,))
    if row[5] < row[6] * 0.5:
        messagebox.showinfo("Certificate", "You need at least 50% correct answers for a certificate.")
        return None

    # html.escape keeps the page safe if a name has a symbol like <
    name = html.escape(row[0])
    details = html.escape(f"Username: {row[1]} | Section: {row[2]}")
    subject = html.escape(f"{row[3]} ({row[4]})")

    page = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Certificate</title>
<style>
@page {{ size: A4 landscape; margin: 10mm; }}
body {{ font-family: Georgia, serif; text-align: center; color: #1f2933; }}
.paper {{ border: 10px double #34186e; padding: 50px; margin: 20px auto; max-width: 850px; }}
h1 {{ font-size: 44px; color: #34186e; margin: 0 0 20px 0; }}
h2 {{ font-size: 36px; margin: 10px; }}
p {{ font-size: 20px; }}
</style>
</head>
<body>
<div class="paper">
<h1>Certificate of Achievement</h1>
<p>This certificate is given to</p>
<h2>{name}</h2>
<p>{details}</p>
<p>for completing the <b>{subject}</b> quiz<br>with <b>{row[5]} of {row[6]}</b> correct answers.</p>
<p>Date: {row[7]}</p>
<p><small>{style.APP_NAME}</small></p>
</div>
</body>
</html>"""

    # Save the file in the "certificates" folder
    folder = os.path.join(database.folder, "certificates")
    if not os.path.exists(folder):
        os.mkdir(folder)
    file_name = os.path.join(folder, f"certificate_{result_id}.html")
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(page)

    webbrowser.open(pathlib.Path(file_name).as_uri())
    return file_name


if __name__ == "__main__":
    # Running this file alone makes the certificate of the last passed quiz
    last = database.fetchone("SELECT id FROM results WHERE correct >= total * 0.5 ORDER BY id DESC")
    if last is None:
        print("No passed quiz yet. First complete a quiz with 5 or more correct answers.")
    else:
        print("Certificate saved:", make_certificate(last[0]))
