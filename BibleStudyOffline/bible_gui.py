# =====================================================================
# BIBLE STUDY VERSE FINDER
# A small desktop app that shows an English (KJV) passage on the left
# and a Tagalog (Ang Dating Biblia, 1905) passage on the right.
# Type a reference such as "John 3:16" or "Genesis 1:1-3" and press Enter.
# =====================================================================


# =====================================================================
# SECTION 1: IMPORTS
# Standard library modules (os, re, tkinter) plus pandas, which is
# installed with: py -m pip install pandas pyarrow
# =====================================================================
import os                     # build file paths relative to this script
import re                     # parse references like "John 3:16"
import tkinter as tk          # the window and its widgets
from tkinter import ttk       # themed widgets (nicer looking buttons)
import pandas as pd           # read the parquet and CSV data files


# =====================================================================
# SECTION 2: SETTINGS
# The values you are most likely to change live here.
# =====================================================================
# Folder that contains this script
FOLDER = os.path.dirname(os.path.abspath(__file__))

# Bible data files (must be in the same folder as this script)
TAGALOG_FILE = os.path.join(FOLDER, "tagalog_bible_tl.parquet")
ENGLISH_FILE = os.path.join(FOLDER, "KJV.csv")

# Text size in the two panes (increase it when projecting for a group)
FONT_SIZE = 14
# Text size of a verse while the mouse is over it
HOVER_FONT_SIZE = 20

# =====================================================================
# SECTION 3: DATA LOADERS
# These functions read the Bible files into dictionaries.
# Each key is (book_number, chapter, verse), for example (43, 3, 16)
# for John 3:16. Using the book number lets English and Tagalog line
# up even though the book names differ (John vs. Juan).
# =====================================================================
def load_tagalog(path):
    """Read the Tagalog parquet file.

    Returns:
        verses: {(book_number, chapter, verse): text}
        books:  {'genesis': 1, 'gen': 1, ...}  (name -> book number)
    """
    df = pd.read_parquet(path)   # load the whole file
    verses = {}
    books = {}

    for row in df.itertuples():  # one row per verse
        key = (int(row.book_number), int(row.chapter), int(row.verse_number))
        text = str(row.text)

        # If a verse is split across rows (parts a and b), join them
        verses[key] = (verses[key] + " " + text) if key in verses else text

        # Remember both the full name and the abbreviation (lowercase)
        books[str(row.book).lower()] = int(row.book_number)
        books[str(row.book_abbr).lower()] = int(row.book_number)

    return verses, books


def load_english(path):
    """Read the KJV CSV file.

    This file has no book number, so books are counted in the order
    they appear (Genesis = 1, Exodus = 2, ...).

    Returns:
        verses: {(book_number, chapter, verse): text}
        books:  {'genesis': 1, ...}
        number: total number of books found (should be 66)
    """
    df = pd.read_csv(path)
    verses = {}
    books = {}
    number = 0          # books counted so far
    last_book = None    # name of the previous row's book

    for row in df.itertuples():
        name = str(row.Book).strip()

        if name != last_book:   # the book changed, so start a new number
            number += 1
            last_book = name
            books[name.lower()] = number

        verses[(number, int(row.Chapter), int(row.Verse))] = str(row.Text)

    return verses, books, number


# =====================================================================
# SECTION 4: LOAD THE DATA
# Runs once when the program starts.
# =====================================================================
TAGALOG, TL_BOOKS = load_tagalog(TAGALOG_FILE)
ENGLISH, EN_BOOKS, book_count = load_english(ENGLISH_FILE)

# Merge the book-name lookups so the user can type "John" (English),
# "Juan" (Tagalog), or an abbreviation such as "Gen"
BOOKS = {**TL_BOOKS, **EN_BOOKS}

# Sanity check: the KJV has 66 books. Anything else means a data problem.
if book_count != 66:
    print(f"WARNING: read {book_count} books from KJV.csv (expected 66)")


# =====================================================================
# SECTION 5: REFERENCE PARSER
# Turns what the user typed into (book, chapter, start, end).
# Example: "Genesis 1:1-3" -> ("genesis", 1, 1, 3)
# =====================================================================
def parse_reference(text):
    # Pattern: book name, space, chapter:verse, optional "-endverse"
    match = re.match(r"^(.+?)\s+(\d+):(\d+)(?:-(\d+))?$", text.strip())
    if not match:
        return None   # invalid format

    book, chapter, start, end = match.groups()
    # With no range, the end verse is the same as the start verse
    return book.lower(), int(chapter), int(start), int(end or start)


# =====================================================================
# SECTION 6: MAIN WINDOW
# Creates the window and splits it into two equal columns.
# =====================================================================
root = tk.Tk()
root.title("Bible Study - English | Tagalog")
root.geometry("1000x500")           # initial window size

root.columnconfigure(0, weight=1)   # left column (English)
root.columnconfigure(1, weight=1)   # right column (Tagalog)
root.rowconfigure(1, weight=1)      # the panes grow when the window grows


# =====================================================================
# SECTION 7: INPUT BOX AND BUTTON (top of the window)
# =====================================================================
top = ttk.Frame(root, padding=10)
top.grid(row=0, column=0, columnspan=2, sticky="ew")

ttk.Label(top, text="Verse:").pack(side="left")

entry = ttk.Entry(top, width=30)    # the user types the reference here
entry.pack(side="left", padx=8)
entry.focus()                       # ready to type as soon as it opens

button = ttk.Button(top, text="Show")
button.pack(side="left")

clear_button = ttk.Button(top, text="Clear")   # empties the input and both panes
clear_button.pack(side="left", padx=8)

# =====================================================================
# SECTION 8: THE TWO PANES (left and right)
# make_pane builds one pane. It is called twice so the code is not
# repeated for each side.
# =====================================================================
def make_pane(parent, title, column):
    frame = ttk.LabelFrame(parent, text=title, padding=5)
    frame.grid(row=1, column=column, sticky="nsew", padx=8, pady=8)
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    # The text box is read-only (state="disabled") to prevent accidental edits
    box = tk.Text(frame, wrap="word", font=("Segoe UI", FONT_SIZE),
                  state="disabled")
    scroll = ttk.Scrollbar(frame, command=box.yview)   # vertical scrollbar
    box.config(yscrollcommand=scroll.set)
    box.grid(row=0, column=0, sticky="nsew")
    scroll.grid(row=0, column=1, sticky="ns")
    return box


en_box = make_pane(root, "English (KJV)", 0)                  # left pane
tl_box = make_pane(root, "Tagalog (Ang Dating Biblia)", 1)    # right pane

# ---------------------------------------------------------------------
# Hover effect: enlarge the verse under the mouse in BOTH panes.
# Each verse is inserted with a tag named "v<number>" (see SECTION 9),
# so we can change the font of just that verse.
# ---------------------------------------------------------------------
hovered_tag = None   # tag of the verse that is currently enlarged


def set_verse_font(tag, size):
    """Change the font size of one verse in both panes."""
    for box in (en_box, tl_box):
        box.tag_config(tag, font=("Segoe UI", size))


def reset_hover():
    """Shrink the enlarged verse (if any) back to normal size."""
    global hovered_tag
    if hovered_tag:
        set_verse_font(hovered_tag, FONT_SIZE)
        hovered_tag = None


def on_mouse_move(event):
    """Find the verse under the mouse and enlarge it."""
    global hovered_tag
    box = event.widget
    index = box.index(f"@{event.x},{event.y}")   # text position under the mouse

    # Look for a verse tag ("v1", "v2", ...) at that position
    tag = None
    for name in box.tag_names(index):
        if name.startswith("v"):
            tag = name
            break

    if tag == hovered_tag:     # still on the same verse, nothing to do
        return

    reset_hover()              # shrink the previous verse
    if tag:
        set_verse_font(tag, HOVER_FONT_SIZE)
        hovered_tag = tag


for box in (en_box, tl_box):
    box.bind("<Motion>", on_mouse_move)           # mouse moves over the pane
    box.bind("<Leave>", lambda e: reset_hover())  # mouse leaves the pane

# =====================================================================
# SECTION 9: "SHOW" LOGIC
# Runs when the Show button is clicked or Enter is pressed.
# =====================================================================
def show_verses(event=None):
    reset_hover()   # make sure no verse is left enlarged from before
    ref = parse_reference(entry.get())   # read and parse the input

    # Unlock both panes so we can write to them, and clear old text
    for box in (en_box, tl_box):
        box.config(state="normal")
        box.delete("1.0", tk.END)

    if ref is None:
        # The input did not match the expected format
        msg = "Invalid format. Try: John 3:16 or Genesis 1:1-3"
        en_box.insert(tk.END, msg)
        tl_box.insert(tk.END, msg)
    else:
        book, chapter, start, end = ref
        book_number = BOOKS.get(book)    # look up the book's number

        if book_number is None:
            # No book matches that name
            msg = f"Unknown book: {book}"
            en_box.insert(tk.END, msg)
            tl_box.insert(tk.END, msg)
        else:
            # Show every verse from start to end
            for verse in range(start, end + 1):
                key = (book_number, chapter, verse)
                en = ENGLISH.get(key, "(not in data)")
                tl = TAGALOG.get(key, "(not in data)")
                tag = f"v{verse}"   # tag name for this verse, e.g. "v16"
                en_box.insert(tk.END, f"{verse}  {en}", tag)   # tagged verse text
                en_box.insert(tk.END, "\n\n")                  # spacing (not tagged)
                tl_box.insert(tk.END, f"{verse}  {tl}", tag)
                tl_box.insert(tk.END, "\n\n")

    # Lock both panes again (read-only)
    for box in (en_box, tl_box):
        box.config(state="disabled")

def clear_all(event=None):
    """Empty the input box and both panes, ready for the next verse."""
    reset_hover()
    entry.delete(0, tk.END)          # clear the typed reference

    for box in (en_box, tl_box):
        box.config(state="normal")   # unlock so we can edit
        box.delete("1.0", tk.END)    # remove all text
        box.config(state="disabled") # lock again (read-only)

    entry.focus()                    # cursor goes back to the input box
# =====================================================================
# SECTION 10: WIRE IT UP AND RUN
# Connects the button and the Enter key to show_verses, then starts the
# window. mainloop() keeps the window open and listening for events.
# =====================================================================
button.config(command=show_verses)    # click on Show
entry.bind("<Return>", show_verses)   # press Enter
clear_button.config(command=clear_all)   # click on Clear
root.bind("<Escape>", clear_all)         # press Esc to clear (optional shortcut)

root.mainloop()