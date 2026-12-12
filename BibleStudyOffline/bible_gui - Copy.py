# Step 1: sample data lang muna : Data Parser
import re
import tkinter as tk
from tkinter import ttk

ENGLISH = {
    ("genesis", 1, 1): "In the beginning God created the heaven and the earth.",
}
TAGALOG = {
    ("genesis", 1, 1): "Nang pasimula ay nilikha ng Dios ang langit at ang lupa.",
}

def parse_reference(text):
    match = re.match(r"^(.+?)\s+(\d+):(\d+)(?:-(\d+))?$", text.strip())
    if not match:
        return None
    book, chapter, start, end = match.groups()
    return book.lower(), int(chapter), int(start), int(end or start)

# Step 2: Gawin ang main window
root = tk.Tk()
root.title("Bible Study - English | Tagalog")
root.geometry("1000x500")

# Dalawang pantay na column na lumalaki kapag pinalaki ang window
root.columnconfigure(0, weight=1)
root.columnconfigure(1, weight=1)
root.rowconfigure(1, weight=1)

#Step 3: Lagyan ng input at button sa itaas
top = ttk.Frame(root, padding=10)
top.grid(row=0, column=0, columnspan=2, sticky="ew")

ttk.Label(top, text="Verse:").pack(side="left")
entry = ttk.Entry(top, width=30)
entry.pack(side="left", padx=8)
entry.focus()
button = ttk.Button(top, text="Show")
button.pack(side="left")

#Step 4: Ang dalawang pane (kaliwa at kanan)
def make_pane(parent, title, column):
    frame = ttk.LabelFrame(parent, text=title, padding=5)
    frame.grid(row=1, column=column, sticky="nsew", padx=8, pady=8)
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    box = tk.Text(frame, wrap="word", font=("Segoe UI", 14), state="disabled")
    scroll = ttk.Scrollbar(frame, command=box.yview)
    box.config(yscrollcommand=scroll.set)
    box.grid(row=0, column=0, sticky="nsew")
    scroll.grid(row=0, column=1, sticky="ns")
    return box

en_box = make_pane(root, "English", 0)
tl_box = make_pane(root, "Tagalog", 1)

#Step 5: Ang logic ng "Show"
def show_verses(event=None):
    ref = parse_reference(entry.get())

    for box in (en_box, tl_box):
        box.config(state="normal")   # kailangan para makapag-edit
        box.delete("1.0", tk.END)    # burahin ang luma

    if ref is None:
        msg = "Mali ang format. Subukan: Genesis 1:1 o Genesis 1:1-3"
        en_box.insert(tk.END, msg)
        tl_box.insert(tk.END, msg)
    else:
        book, chapter, start, end = ref
        for verse in range(start, end + 1):
            key = (book, chapter, verse)
            en = ENGLISH.get(key, "(wala sa data)")
            tl = TAGALOG.get(key, "(wala sa data)")
            en_box.insert(tk.END, f"{verse}  {en}\n\n")
            tl_box.insert(tk.END, f"{verse}  {tl}\n\n")

    for box in (en_box, tl_box):
        box.config(state="disabled")  # read-only ulit

button.config(command=show_verses)
entry.bind("<Return>", show_verses)   # Enter key = Show

root.mainloop()