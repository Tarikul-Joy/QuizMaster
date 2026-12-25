# style.py
# Colors, dark mode, buttons and the page background.
# Every page uses these functions, so all pages look the same.

from tkinter import *
from tkinter import ttk

APP_NAME = "Quiz Application"
WIDTH = 960
HEIGHT = 600

# Things that every page needs to remember
state = {
    "mode": "light",     # light or dark
    "user": None,        # the student who is logged in
    "subject": None,     # the subject that was chosen
    "level": "easy",     # the level that was chosen
    "board_subject": "All Subjects",     # what the leaderboard shows
    "board_view": "Merit List"
}

light = {"card": "#ffffff", "text": "#1f2933", "soft": "#5f6b7a", "box": "#eef2f7",
         "top": (43, 192, 196), "bottom": (52, 24, 110)}
dark = {"card": "#1f2430", "text": "#f2f2f2", "soft": "#a9b4c2", "box": "#2d3444",
        "top": (24, 60, 72), "bottom": (14, 10, 34)}

BLUE = "#3563b8"
GREEN = "#1e7e34"
PURPLE = "#6f42c1"
GRAY = "#5a6570"
RED = "#c82333"
ORANGE = "#b85c00"


def color(name):
    if state["mode"] == "dark":
        return dark[name]
    return light[name]


# ---------- Window ----------

def start(page):
    # Opens the window and shows the first page
    root = Tk()
    root.title(APP_NAME)
    root.geometry(f"{WIDTH}x{HEIGHT}")
    root.resizable(False, False)
    page(root)
    fade_in(root, 0.0)
    root.mainloop()


def fade_in(root, alpha):
    # The window slowly becomes visible
    alpha = alpha + 0.1
    if alpha < 1:
        root.attributes("-alpha", alpha)
        root.after(25, fade_in, root, alpha)
    else:
        root.attributes("-alpha", 1.0)


def new_page(root, page, title, width=860, height=500, links=()):
    # Clears the window, draws the background and returns an empty card.
    # page  = the function that draws this page (dark mode draws it again)
    # links = buttons for the top bar: [text, function]
    for widget in root.winfo_children():
        widget.destroy()

    # Background: many thin lines, each with a slightly different color
    canvas = Canvas(root, width=WIDTH, height=HEIGHT, highlightthickness=0)
    canvas.place(x=0, y=0)
    top = color("top")
    bottom = color("bottom")
    for y in range(0, HEIGHT, 4):
        red = top[0] + (bottom[0] - top[0]) * y // HEIGHT
        green = top[1] + (bottom[1] - top[1]) * y // HEIGHT
        blue = top[2] + (bottom[2] - top[2]) * y // HEIGHT
        line_color = f"#{red:02x}{green:02x}{blue:02x}"
        canvas.create_rectangle(0, y, WIDTH, y + 4, fill=line_color, outline=line_color)

    # Top bar
    bar = Frame(root, bg="#17202e")
    bar.place(x=0, y=0, width=WIDTH, height=44)
    Label(bar, text=title, font=("Arial", 14, "bold"), bg="#17202e", fg="white").pack(side=LEFT, padx=14)

    if page is not None:
        text = "Dark Mode"
        if state["mode"] == "dark":
            text = "Light Mode"
        button(bar, text, GRAY, lambda: change_mode(root, page), size=10).pack(side=RIGHT, padx=(4, 12))
    for link in reversed(links):
        button(bar, link[0], "#2f3e55", link[1], size=10).pack(side=RIGHT, padx=4)

    # Card
    card = Frame(root, bg=color("card"))
    card.place(x=(WIDTH - width) // 2, y=44 + (HEIGHT - 44 - height) // 2,
               width=width, height=height)
    return card


def change_mode(root, page):
    if state["mode"] == "light":
        state["mode"] = "dark"
    else:
        state["mode"] = "light"
    page(root)


# ---------- Small parts of a page ----------

def button(parent, text, normal_color, command, size=12, width=0):
    btn = Button(parent, text=text, bg=normal_color, fg="white", command=command,
                 font=("Arial", size, "bold"), width=width, bd=0, padx=12, pady=4,
                 activebackground=normal_color, activeforeground="white", cursor="hand2")
    add_hover(btn, normal_color)
    return btn


def add_hover(btn, normal_color):
    # The button becomes darker when the mouse is over it
    red = int(normal_color[1:3], 16) * 7 // 10
    green = int(normal_color[3:5], 16) * 7 // 10
    blue = int(normal_color[5:7], 16) * 7 // 10
    hover_color = f"#{red:02x}{green:02x}{blue:02x}"
    btn.bind("<Enter>", lambda event: btn.config(bg=hover_color))
    btn.bind("<Leave>", lambda event: btn.config(bg=normal_color))


def label(parent, text, size=12, bold=False, soft=False, wrap=0):
    font = ("Arial", size)
    if bold:
        font = ("Arial", size, "bold")
    text_color = color("text")
    if soft:
        text_color = color("soft")
    return Label(parent, text=text, font=font, bg=parent["bg"], fg=text_color,
                 wraplength=wrap, justify=LEFT)


def entry(parent, width=32, hide=False):
    box = Entry(parent, width=width, font=("Arial", 12), bg=color("box"), fg=color("text"),
                insertbackground=color("text"), relief=FLAT, highlightthickness=1,
                highlightbackground=color("soft"), highlightcolor=BLUE)
    if hide:
        box.config(show="*")
    return box


def dropdown(parent, values, variable, width=18):
    return ttk.Combobox(parent, values=values, textvariable=variable, width=width,
                        state="readonly", font=("Arial", 11))


def table(parent, columns, widths, height=10):
    # Makes a table with a scrollbar
    look = ttk.Style()
    look.theme_use("clam")
    look.configure("Treeview", background=color("card"), fieldbackground=color("card"),
                   foreground=color("text"), font=("Arial", 11), rowheight=26)
    look.configure("Treeview.Heading", background=color("box"), foreground=color("text"),
                   font=("Arial", 11, "bold"))
    look.map("Treeview.Heading", background=[("active", color("box"))])
    look.map("Treeview", background=[("selected", BLUE)], foreground=[("selected", "white")])

    frame = Frame(parent, bg=color("card"))
    frame.pack(pady=6)
    scrollbar = Scrollbar(frame)
    scrollbar.pack(side=RIGHT, fill=Y)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height,
                        yscrollcommand=scrollbar.set)
    for i in range(len(columns)):
        tree.heading(columns[i], text=columns[i])
        tree.column(columns[i], width=widths[i], anchor=CENTER)
    tree.tag_configure("me", background="#ffe08a", foreground="#1f2933")
    tree.pack()
    scrollbar.config(command=tree.yview)
    return tree


# Run this file alone to see the design
def show_example(root):
    card = new_page(root, show_example, "Design Example", 500, 300)
    label(card, "This is a card", 20, bold=True).pack(pady=20)
    entry(card).pack(pady=10)
    button(card, "This is a button", BLUE, lambda: print("Clicked")).pack(pady=10)


if __name__ == "__main__":
    start(show_example)
