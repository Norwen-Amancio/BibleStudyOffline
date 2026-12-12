# Bible Study Verse Finder

Type a Bible reference such as `John 3:16` or `Genesis 1:1-3` and read it in **English and Tagalog side by side**, English on the left and Tagalog on the right. Built in Python for a weekly Bible study group.

There are two versions in this repository:

| | Desktop (offline) | Web (online) |
|---|---|---|
| Folder | [`desktop/`](desktop/) | [`web/`](web/) |
| Interface | Tkinter window | Browser (Flask app on localhost) |
| English | KJV (CSV file) | NKJV via API.Bible |
| Tagalog | Ang Dating Biblia (1905), parquet file | Ang Salita ng Dios (Tagalog Contemporary Bible) via API.Bible |
| Needs internet | No (after downloading the data once) | Yes |
| Extras | Clear button, hover to enlarge a verse | Clear button, hover to highlight a verse, saved search history, text size buttons |

> **No Bible text is included in this repository.** The desktop version needs data files you download yourself, and the web version fetches text from API.Bible with your own API key. See [Copyright and licensing](#copyright-and-licensing).

<!-- Add your own screenshots to a docs/ folder and uncomment these lines:
![Desktop version](docs/desktop.png)
![Web version](docs/web.png)
-->

---

## Repository layout

```
bible-study-verse-finder/
├── README.md
├── .gitignore
├── desktop/
│   ├── bible_gui.py            # Tkinter app (offline)
│   └── requirements.txt        # pandas, pyarrow
└── web/
    ├── app.py                  # Flask web server
    ├── bible_core.py           # config, book list, reference parser, API calls
    ├── history_store.py        # saves searches to history.json
    ├── list_bibles.py          # helper: lists the Bible IDs your API key can use
    ├── config.example.json     # copy to config.json and fill in
    ├── requirements.txt        # flask, requests
    └── templates/
        └── index.html          # the web page
```

Files that are created on your machine and must **not** be committed: `web/config.json` (contains your API key), `web/history.json`, and the downloaded data files for the desktop version.

---

## Web version (online)

Fetches two licensed translations from [API.Bible](https://api.bible) and shows them in two panes. Your API key stays on the server (`app.py`) and is never sent to the browser.

### Features

- English and Tagalog side by side
- Verse range support (`John 3:16-18`)
- Hover over a verse to highlight and enlarge it in **both** panes
- Search history saved to `history.json`, grouped by date (handy for listing the passages for each study)
- **A-** / **A+** buttons to change the text size (useful when projecting)
- Clear button, **Enter** to search, **Esc** to clear
- Copyright notice from the API displayed under each passage

### Requirements

- Python 3.9 or newer
- A free API.Bible account and API key
- Internet connection

### Setup

**1. Get an API key.**
Create an account at [api.bible](https://api.bible), then find your API key on your dashboard. On the free Starter plan you can pick a small number of licensed Bibles for non-commercial use, plus all open-access Bibles. Add the translations you want to your plan in the dashboard.

**2. Install the dependencies.**

```
cd web
py -m pip install -r requirements.txt
```

On macOS or Linux, use `python3` instead of `py`.

**3. Create your config file.**
Copy `config.example.json` to `config.json` and put in your API key:

```json
{
  "api_key": "PASTE-YOUR-KEY-HERE",
  "english_bible_id": "PASTE-ENGLISH-BIBLE-ID",
  "tagalog_bible_id": "PASTE-TAGALOG-BIBLE-ID",
  "english_label": "NKJV",
  "tagalog_label": "Ang Salita ng Dios (Tagalog Contemporary Bible)"
}
```

Never commit `config.json`. If your key is ever exposed, create a new one in the API.Bible dashboard.

**4. Find the Bible IDs.**
Each translation has its own ID, which is different from your API key. This helper lists the NKJV and the Tagalog Bibles that your key is allowed to use:

```
py list_bibles.py
```

Copy the ID (first column) of the translations you want into `config.json`. Any Bible available to your key works, so you can swap in other translations by changing the IDs and labels.

**5. Run the app.**

```
py app.py
```

Open <http://127.0.0.1:5000> in your browser. The config file is read once at startup, so restart the server after editing `config.json`.

### Using the web version

Type a reference in the box and press **Enter**.

| Input | Result |
|---|---|
| `John 3:16` | one verse |
| `Genesis 1:1-3` | a range within one chapter |
| `1 John 1:9`, `1jn 1:9` | numbered books work with or without a space |
| `Ps 23:1-6` | common abbreviations work |

Click **History** to see previous searches. Click an entry to open it again, or **×** to remove it.

### Sharing with other devices

By default the server listens on `127.0.0.1`, so only your computer can open it. To let another device use it:

1. In `app.py`, change the last line to `app.run(host="0.0.0.0", port=5000, debug=False)`. Keep `debug=False`: debug mode must never be exposed to a network.
2. Allow Python through your firewall for **Private** networks only.
3. Open `http://<your-computer's-IP>:5000` from the other device on the same Wi-Fi.

To reach it from outside your home, use a private network tool such as [Tailscale](https://tailscale.com) instead of opening a port on your router. Do not publish this app on the public internet without checking the API.Bible terms for your plan, because it serves licensed text and has no login.

---

## Desktop version (offline)

A Tkinter window that reads local data files. It works without internet once the files are downloaded.

### Features

- English (KJV) on the left, Tagalog (Ang Dating Biblia, 1905) on the right
- Verse range support
- Hover over a verse to enlarge it
- Clear button and **Esc** shortcut
- Accepts English or Tagalog book names and abbreviations (for example `John`, `Juan`, `Gen`)
- Built-in check that warns if the English file does not contain 66 books

### Requirements

- Python 3.9 or newer, with Tkinter (included in the standard Windows installer from python.org)
- `pandas` and `pyarrow`

### Setup

**1. Download the data.** Put both files in the `desktop/` folder, next to `bible_gui.py`.

- **English:** a KJV CSV from the [scrollmapper/bible_databases](https://github.com/scrollmapper/bible_databases) repository. The code expects a file named `KJV.csv` with the columns `Book`, `Chapter`, `Verse`, `Text`, with the books in the standard Bible order (Genesis first, Revelation last).
- **Tagalog:** the Ang Dating Biblia (1905) parquet file from the [k-mktr/tagalog_bible_tl](https://huggingface.co/datasets/k-mktr/tagalog_bible_tl) dataset on Hugging Face (use the **Files and versions** tab). The code uses these columns: `book_number`, `book`, `book_abbr`, `chapter`, `verse_number`, `text`.

**2. Install the dependencies.**

```
cd desktop
py -m pip install -r requirements.txt
```

**3. Set the file names.** Open `bible_gui.py` and edit the settings section so the names match your downloaded files:

```python
TAGALOG_FILE = os.path.join(FOLDER, "your-tagalog-file.parquet")
ENGLISH_FILE = os.path.join(FOLDER, "KJV.csv")
FONT_SIZE = 14
```

**4. Run it.**

```
py bible_gui.py
```

### How the two languages line up

The English file has no book numbers, so the program counts the books in order (Genesis = 1 ... Revelation = 66). The Tagalog file already has `book_number`. Both versions are stored by `(book number, chapter, verse)`, which lets `John` and `Juan` find the same verse.

---

## How it works

- **Reference parser:** a regular expression turns `Genesis 1:1-3` into a book, chapter, start verse and end verse.
- **Desktop:** loads both files into dictionaries at startup, then looks up each verse in memory.
- **Web:** `bible_core.py` converts the reference to an API.Bible passage ID (for example `JHN.3.16-JHN.3.18`), requests it for both Bibles, and splits the returned text into verses (`[16] ...`, `[17] ...`) so the page can highlight matching verses in both panes. `app.py` exposes `/api/passage` and the history endpoints, and `index.html` draws the result.

---

## Troubleshooting

| Problem | What to try |
|---|---|
| `Python was not found` on Windows | Use `py` instead of `python`, or reinstall Python and tick **Add python.exe to PATH**. |
| `No module named ...` | Run `py -m pip install -r requirements.txt` inside the version's folder. |
| `TemplateNotFound: index.html` (web) | The page must be at `web/templates/index.html`, next to `app.py`. |
| `403 Invalid API key` (web) | `config.json` still has the placeholder, or the key was copied incorrectly. Paste the real key, then restart the server. |
| `403` or `404` for one pane (web) | That Bible ID is wrong or not part of your plan. Run `py list_bibles.py` and copy the ID again. |
| Config changes are ignored (web) | Restart `app.py`. The config is read only at startup. |
| `IndentationError` | Python needs consistent indentation (4 spaces). Re-check the pasted code. |
| `WARNING: read N books from KJV.csv` (desktop) | The CSV is missing books or is not in the standard order. |

---

## Limitations

- One chapter per search. Ranges such as `John 3:16-4:2` and whole-chapter lookups like `John 3` are not supported yet.
- The web version understands English book names and abbreviations. You can add more spellings (for example Tagalog names) to `EXTRA_NAMES` in `bible_core.py`.
- Verse numbering can differ between translations. Verses are matched by number, so a verse that one translation splits or merges may not highlight in both panes.

---

## Copyright and licensing

- This repository contains **code only**. It does not include or redistribute any Bible text.
- The web version fetches licensed translations (for example the NKJV and Biblica's Tagalog Contemporary Bible) through API.Bible. Their use is governed by the [API.Bible terms](https://api.bible) and by each translation's copyright holder. The app displays the copyright notice returned by the API.
- The free API.Bible plan is for non-commercial use. Read the terms before hosting the app publicly.
- For the desktop version, check the license of each dataset you download before using or sharing it.

---

## Ideas for later

- Next and previous verse buttons
- Dark mode for projectors
- Whole-chapter lookups and cross-chapter ranges
- Tagalog book names in the web version

---

## License

Add a license for the code of your choice (for example MIT) as a `LICENSE` file, and mention it here.
