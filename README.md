# Quiz Application (Python + Tkinter)

Developed by **Tarikul Islam Joy**

## Kivabe run korben (VS Code)

1. Zip file ta **Extract** korun (zip er vitor theke run korben na).
2. VS Code > File > Open Folder > `QuizMaster` folder select korun.
3. `main.py` open kore upore dan pasher **Run** button (▶) chapun.

Alada kichu install korte hobe na, shudhu Python 3 lagbe. Database (`quiz.db`) prothom bar run korle nijei toiri hoy.

## Login

| Ke | Username / Roll | Password |
|---|---|---|
| Admin | admin | admin123 |
| Student | Create Account e jekono username ar password diye account banaben | |

Admin password ta Admin Panel > Password tab theke bodle niben.

## Kon file e ki ache (protita file alada run kora jay)

| File | Kaj |
|---|---|
| main.py | Puro project start |
| subjects.py | 10 ta subject er panel |
| login.py | Student login |
| register.py | Create Account |
| dashboard.py | Login er por student er home page |
| quiz.py | Quiz window: 10 MCQ (ek page e 5 ta), 10 minute, auto submit |
| result.py | 10 tar modde koyta thik, position, shob answer |
| leaderboard.py | Merit List ar All Results (protita saved quiz) |
| my_profile.py | Extra 1: profile, quiz history, password change |
| practice.py | Extra 2: vul question abar practice |
| certificate.py | Extra 3: certificate (print / PDF) |
| admin_login.py | Admin login |
| admin.py | Admin panel (age admin login chaibe) |
| database.py | Database er shob kaj |
| questions.py | 300 ta question |
| style.py | Color, dark mode, button |

`dashboard.py`, `quiz.py`, `result.py`, `my_profile.py` ba `practice.py` alada run korle "Demo Student" (username: demo, password: demo) toiri hoy. Admin Panel > Students theke delete kora jay.

## Score

- Easy = 1, Medium = 2, Hard = 3 point (protita thik answer er jonno)
- Protita subject er best score merit list e jay. Score shoman hole je kom shomoy niyeche she age.

## Nijer moto bodlano

- Question: `questions.py` file e likha. Admin Panel theke shudhu dekha ar delete kora jay. `questions.py` shudhu notun database banate lage, tai oi file bodlale `quiz.db` delete kore abar run korte hobe (tokhon shob student ar score o muche jabe).
- Quiz er shomoy: `quiz.py` er `QUIZ_SECONDS`

## Ager version er data rakhte chaile

Purono folder er `quiz.db` file ta copy kore notun `QuizMaster` folder e rakhun. Ager roll number tai ekhon username.

## Project Report

[Download Project Report (PDF)](https://github.com/Tarikul-Joy/QuizMaster/raw/main/QuizMaster-Project-Report.pdf)
