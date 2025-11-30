import os
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from PIL import Image, ImageTk
import csv
import requests
from bs4 import BeautifulSoup
# ------------------------------
# SETTINGS https://ar.wikipedia.org/wiki/لهجات_عربية
# ------------------------------
DIALECTS = [
    ("Algeria", "dz.png"),
    ("Egypt", "eg.png"),
    ("Morocco", "ma.png"),
    ("Tunisia", "tn.png"),
    ("Libya", "ly.png"),
    ("Sudan", "sd.png"),
    ("Palestine", "ps.png"),
    ("Lebanon", "lb.png"),
    ("Syria", "sy.png"),
    ("Iraq", "iq.png"),
    ("Saudi Arabia", "sa.png"),
    ("MSA", "msa.png"),
    ("Other", "other.png")
]

FLAGS_FOLDER = "flags/"
OUTPUT_FILE = "labels.csv"

SENTENCES = []
current_index = 0

# ------------------------------
# DARK MODE COLORS
# ------------------------------
BG = "#1e1e1e"
FG = "#ffffff"
BOX = "#2b2b2b"
BTN_BLUE = "#007bff"
BTN_YELLOW = "#e6a400"

# ------------------------------
# PROGRESS VARIABLES
# ------------------------------
progress_text = None
progress_bar = None

# ------------------------------
# FUNCTIONS
# ------------------------------
def update_progress():
    """Update progress bar and label."""
    if not SENTENCES:
        return
    progress = (current_index / len(SENTENCES)) * 100
    progress_bar["value"] = progress
    progress_text.set(f"{current_index} / {len(SENTENCES)} labeled")

# ------------------------------
# LOAD DATASET FROM FILE
# ------------------------------
def load_dataset():
    global SENTENCES, current_index

    file_path = filedialog.askopenfilename(
        title="Select dataset file",
        filetypes=[("Text Files", "*.txt")]
    )

    if not file_path:
        return

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            SENTENCES = [line.strip() for line in f.readlines() if line.strip()]

        if not SENTENCES:
            messagebox.showerror("Error", "The file is empty.")
            return

        current_index = 0
        text_var.set(SENTENCES[current_index])
        update_progress()
        messagebox.showinfo("Loaded", "Dataset loaded successfully!")

    except Exception as e:
        messagebox.showerror("Error", str(e))

# ------------------------------
# FETCH DATASET FROM URL
# ------------------------------
def fetch_from_url(url):
    global SENTENCES, current_index
    if not url.startswith("http://") and not url.startswith("https://"):
        messagebox.showerror("Error", "Please enter a valid URL starting with http:// or https://")
        return

    try:
        headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

        response = requests.get(url, headers=headers)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        text = soup.get_text(separator="\n")
        lines = [line.strip() for line in text.split("\n") if line.strip()]

        if not lines:
            messagebox.showerror("Error", "No text found at this URL.")
            return

        SENTENCES = lines
        current_index = 0
        text_var.set(SENTENCES[current_index])
        update_progress()
        messagebox.showinfo("Success", "Content loaded from URL!")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to fetch URL:\n{e}")

# ------------------------------
# SAVE LABEL
# ------------------------------
def save_label(label):
    global current_index

    if not SENTENCES:
        messagebox.showwarning("Warning", "Please load a dataset first.")
        return

    with open(OUTPUT_FILE, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([SENTENCES[current_index], label])

    current_index += 1
    show_next_sentence()
    update_progress()

# ------------------------------
# SHOW NEXT SENTENCE
# ------------------------------
def show_next_sentence():
    global current_index

    if current_index >= len(SENTENCES):
        messagebox.showinfo("Done", "All sentences labeled!")
        try:
            os.startfile(OUTPUT_FILE)  # Windows
        except:
            pass
        root.quit()
        return

    text_var.set(SENTENCES[current_index])
    update_progress()

# ------------------------------
# MAIN WINDOW
# ------------------------------
root = tk.Tk()
root.title("Arabic Dialect Labeling Tool")
root.geometry("1000x850")
root.config(bg=BG)

# ------------------------------
# TITLE
# ------------------------------
title_label = tk.Label(
    root,
    text="Arabic Dialect Labeling Tool",
    font=("Arial", 28, "bold"),
    bg=BG,
    fg=FG
)
title_label.pack(pady=10)

# ------------------------------
# ------------------------------
# URL INPUT (SIDE BY SIDE)
# ------------------------------
url_frame = tk.Frame(root, bg=BG)
url_frame.pack(pady=10)

url_var = tk.StringVar()
url_entry = tk.Entry(
    url_frame,
    textvariable=url_var,
    font=("Arial", 16),
    width=50
)
url_entry.pack(side="left", padx=5)

fetch_btn = tk.Button(
    url_frame,
    text="Fetch from URL",
    font=("Arial", 14, "bold"),
    command=lambda: fetch_from_url(url_var.get()),
    bg=BTN_BLUE,
    fg=FG,
    padx=10,
)
fetch_btn.pack(side="left", padx=5)


# ------------------------------
# LOAD DATASET BUTTON
# ------------------------------
load_btn = tk.Button(
    root,
    text="Load Dataset from File",
    font=("Arial", 18, "bold"),
    command=load_dataset,
    bg=BTN_BLUE,
    fg=FG,
    padx=20,
    pady=10
)
load_btn.pack(pady=10)

# ------------------------------
# SENTENCE BOX
# ------------------------------
text_var = tk.StringVar()
sentence_label = tk.Label(
    root,
    textvariable=text_var,
    font=("Arial", 22),
    bg=BOX,
    fg=FG,
    wraplength=800,
    width=50,
    height=2,
    relief="solid",
    bd=2,
    padx=10,
    pady=10
)
sentence_label.pack(pady=20)

# ------------------------------
# PROGRESS BAR
# ------------------------------
progress_text = tk.StringVar(value="0 / 0 labeled")
progress_label = tk.Label(
    root,
    textvariable=progress_text,
    font=("Arial", 16),
    bg=BG,
    fg=FG
)
progress_label.pack(pady=(0, 5))

progress_bar = ttk.Progressbar(
    root,
    orient="horizontal",
    mode="determinate",
    length=600
)
progress_bar.pack(pady=10)

# Dark style
style = ttk.Style()
style.theme_use("clam")
style.configure("TProgressbar", troughcolor="#333", background="#28a745")

# ------------------------------
# FLAG BUTTONS (2 ROWS)
# ------------------------------
buttons_frame = tk.Frame(root, bg=BG)
buttons_frame.pack(pady=20)

row1 = tk.Frame(buttons_frame, bg=BG)
row1.pack(pady=5)
row2 = tk.Frame(buttons_frame, bg=BG)
row2.pack(pady=5)

half = len(DIALECTS) // 2
for index, (dialect, flag_file) in enumerate(DIALECTS):
    try:
        img = Image.open(FLAGS_FOLDER + flag_file).resize((80, 50))
        photo = ImageTk.PhotoImage(img)
    except:
        continue

    btn = tk.Button(
        row1 if index < half else row2,
        image=photo,
        command=lambda d=dialect: save_label(d),
        bd=1,
        relief="solid",
        bg=BG
    )
    btn.image = photo
    btn.pack(side="left", padx=10)

# ------------------------------
# SKIP BUTTON
# ------------------------------
skip_btn = tk.Button(
    root,
    text="Skip",
    font=("Arial", 20, "bold"),
    command=lambda: save_label("Skipped"),
    bg=BTN_YELLOW,
    fg=FG,
    padx=20,
    pady=10,
    width=10
)
skip_btn.pack(pady=30)

root.mainloop()
