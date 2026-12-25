# database.py
# All the database work is in this file.
# We use SQLite because it comes with Python (no installation needed).
# The SQL is the same style as https://www.w3schools.com/python/python_mysql_getstarted.asp

import sqlite3
import hashlib
import os
import random
from datetime import datetime
from questions import question_bank

# quiz.db is always created in the same folder as this file
folder = os.path.dirname(os.path.abspath(__file__))
db_file = os.path.join(folder, "quiz.db")

# Points for one correct answer
points = {"easy": 1, "medium": 2, "hard": 3}


# ---------- Basic functions ----------

def execute(sql, values=()):
    mydb = sqlite3.connect(db_file)
    mycursor = mydb.cursor()
    mycursor.execute(sql, values)
    mydb.commit()
    new_id = mycursor.lastrowid
    mydb.close()
    return new_id


def fetchall(sql, values=()):
    mydb = sqlite3.connect(db_file)
    mycursor = mydb.cursor()
    mycursor.execute(sql, values)
    myresult = mycursor.fetchall()
    mydb.close()
    return myresult


def fetchone(sql, values=()):
    myresult = fetchall(sql, values)
    if len(myresult) > 0:
        return myresult[0]
    return None


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def today():
    return datetime.now().strftime("%d-%m-%Y %I:%M %p")


# ---------- Create the tables ----------

def create_tables():
    execute("""CREATE TABLE IF NOT EXISTS students (
        rollno TEXT PRIMARY KEY, name TEXT, section TEXT, password TEXT)""")
    execute("""CREATE TABLE IF NOT EXISTS admins (
        username TEXT PRIMARY KEY, password TEXT)""")
    execute("""CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, difficulty TEXT, question TEXT,
        op1 TEXT, op2 TEXT, op3 TEXT, op4 TEXT, correct INTEGER)""")
    execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT, rollno TEXT, subject TEXT, difficulty TEXT,
        correct INTEGER, total INTEGER, score INTEGER, seconds INTEGER, date TEXT)""")
    execute("""CREATE TABLE IF NOT EXISTS mistakes (
        rollno TEXT, question_id INTEGER, PRIMARY KEY (rollno, question_id))""")
    execute("""CREATE TABLE IF NOT EXISTS notices (
        id INTEGER PRIMARY KEY AUTOINCREMENT, message TEXT, date TEXT)""")

    # The first admin account
    if fetchone("SELECT * FROM admins") is None:
        execute("INSERT INTO admins VALUES (?, ?)", ("admin", hash_password("admin123")))

    # Copy the question bank into the database (only the first time)
    if fetchone("SELECT * FROM questions") is None:
        add_question_bank()


def add_question_bank():
    rows = []
    for subject in question_bank:
        for level in question_bank[subject]:
            for item in question_bank[subject][level]:
                options = item[1:]
                random.shuffle(options)
                correct = options.index(item[1]) + 1
                rows.append((subject, level, item[0], options[0], options[1],
                             options[2], options[3], correct))

    mydb = sqlite3.connect(db_file)
    mycursor = mydb.cursor()
    sql = """INSERT INTO questions (subject, difficulty, question, op1, op2, op3, op4, correct)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
    mycursor.executemany(sql, rows)
    mydb.commit()
    mydb.close()


# ---------- Students ----------
# The username of a student is saved in the column "rollno"

def add_student(name, rollno, section, password):
    # Returns False if the username is already used
    if fetchone("SELECT * FROM students WHERE rollno = ?", (rollno,)):
        return False
    execute("INSERT INTO students (rollno, name, section, password) VALUES (?, ?, ?, ?)",
            (rollno, name, section, hash_password(password)))
    return True


def check_student(rollno, password):
    # Returns the student as a dictionary, or None if the login is wrong
    row = fetchone("SELECT rollno, name, section FROM students WHERE rollno = ? AND password = ?",
                   (rollno, hash_password(password)))
    if row is None:
        return None
    return {"rollno": row[0], "name": row[1], "section": row[2]}


def check_admin(username, password):
    row = fetchone("SELECT * FROM admins WHERE username = ? AND password = ?",
                   (username, hash_password(password)))
    return row is not None


def delete_student(rollno):
    execute("DELETE FROM students WHERE rollno = ?", (rollno,))
    execute("DELETE FROM results WHERE rollno = ?", (rollno,))
    execute("DELETE FROM mistakes WHERE rollno = ?", (rollno,))


def get_demo_student():
    # Used only when you run one page alone (for example: quiz.py)
    add_student("Demo Student", "demo", "A", "demo")
    return check_student("demo", "demo")


# ---------- Questions ----------

def make_question(row):
    # Changes one database row into a dictionary with mixed options
    options = [row[2], row[3], row[4], row[5]]
    answer = options[row[6] - 1]
    random.shuffle(options)
    return {"id": row[0], "question": row[1], "options": options, "answer": answer}


def get_quiz_questions(subject, level):
    # 10 random questions
    rows = fetchall("""SELECT id, question, op1, op2, op3, op4, correct FROM questions
                       WHERE subject = ? AND difficulty = ?
                       ORDER BY RANDOM() LIMIT 10""", (subject, level))
    question_list = []
    for row in rows:
        question_list.append(make_question(row))
    return question_list


def get_mistake_questions(rollno):
    # The questions this student answered wrong before
    rows = fetchall("""SELECT questions.id, question, op1, op2, op3, op4, correct
                       FROM questions INNER JOIN mistakes ON questions.id = mistakes.question_id
                       WHERE mistakes.rollno = ? ORDER BY RANDOM()""", (rollno,))
    question_list = []
    for row in rows:
        question_list.append(make_question(row))
    return question_list


def add_mistake(rollno, question_id):
    execute("INSERT OR IGNORE INTO mistakes VALUES (?, ?)", (rollno, question_id))


def remove_mistake(rollno, question_id):
    execute("DELETE FROM mistakes WHERE rollno = ? AND question_id = ?", (rollno, question_id))


# ---------- Results and merit list ----------

def save_result(rollno, subject, level, correct, total, seconds):
    score = correct * points[level]
    return execute("""INSERT INTO results
                      (rollno, subject, difficulty, correct, total, score, seconds, date)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                   (rollno, subject, level, correct, total, score, seconds, today()))


def get_merit_list(subject="All Subjects"):
    # Only the best result of a student in each subject is counted.
    # Higher score is first. If the score is equal, less time is first.
    # Each item of the list: [rollno, name, section, score, seconds]
    rows = fetchall("""SELECT students.rollno, name, section, score, seconds, subject
                       FROM results INNER JOIN students ON results.rollno = students.rollno
                       ORDER BY score DESC, seconds ASC""")
    counted = []
    merit = {}
    for row in rows:
        rollno = row[0]
        if subject != "All Subjects" and row[5] != subject:
            continue
        if (rollno, row[5]) in counted:
            continue
        counted.append((rollno, row[5]))

        if rollno not in merit:
            merit[rollno] = [rollno, row[1], row[2], 0, 0]
        merit[rollno][3] += row[3]
        merit[rollno][4] += row[4]

    merit_list = list(merit.values())
    merit_list.sort(key=lambda student: (-student[3], student[4]))
    return merit_list


def get_all_results(subject="All Subjects"):
    # Every saved quiz of every student, newest first
    sql = """SELECT students.rollno, name, subject, difficulty, correct, total, score, seconds, date
             FROM results INNER JOIN students ON results.rollno = students.rollno"""
    if subject == "All Subjects":
        return fetchall(sql + " ORDER BY results.id DESC")
    return fetchall(sql + " WHERE subject = ? ORDER BY results.id DESC", (subject,))


def get_position(rollno, subject="All Subjects"):
    # Returns 1 for the first student, 2 for the second... and 0 if not in the list
    position = 1
    for student in get_merit_list(subject):
        if student[0] == rollno:
            return position
        position += 1
    return 0


def show_time(seconds):
    # 125 seconds becomes 02:05
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


# The tables are ready as soon as any file imports this file
create_tables()


# Run this file alone to test the database
if __name__ == "__main__":
    print("Database file:", db_file)
    print("Questions:", fetchone("SELECT COUNT(*) FROM questions")[0])
    print("Students:", fetchone("SELECT COUNT(*) FROM students")[0])
    print("Quizzes taken:", fetchone("SELECT COUNT(*) FROM results")[0])
