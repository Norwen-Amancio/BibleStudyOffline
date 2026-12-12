# =====================================================================
# BIBLE CORE
# Shared logic: config, book list, reference parsing, API.Bible calls.
# There is no GUI code here, so any front end (web or desktop) can
# import it.
# =====================================================================
import json
import os
import re
import requests


# =====================================================================
# SECTION 1: SETTINGS AND CONFIG
# The API key and Bible IDs live in config.json, NOT in the code, so
# the key never ends up on GitHub.
# =====================================================================
FOLDER = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(FOLDER, "config.json")
API_URL = "https://rest.api.bible/v1"


def load_config(path):
    """Read config.json, or stop with a clear message if it is missing."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise SystemExit("config.json not found. Create it next to this script.")


CONFIG = load_config(CONFIG_FILE)
API_KEY = CONFIG["api_key"]
ENGLISH_ID = CONFIG["english_bible_id"]
TAGALOG_ID = CONFIG["tagalog_bible_id"]
ENGLISH_LABEL = CONFIG.get("english_label", "English")
TAGALOG_LABEL = CONFIG.get("tagalog_label", "Tagalog")


# =====================================================================
# SECTION 2: BOOK LIST
# API.Bible identifies books by short codes (GEN, EXO, ... JHN).
# Each entry is (code, full name, common abbreviation).
# =====================================================================
BOOKS = [
    ("GEN", "Genesis", "Gen"), ("EXO", "Exodus", "Exod"),
    ("LEV", "Leviticus", "Lev"), ("NUM", "Numbers", "Num"),
    ("DEU", "Deuteronomy", "Deut"), ("JOS", "Joshua", "Josh"),
    ("JDG", "Judges", "Judg"), ("RUT", "Ruth", "Ru"),
    ("1SA", "1 Samuel", "1Sam"), ("2SA", "2 Samuel", "2Sam"),
    ("1KI", "1 Kings", "1Kgs"), ("2KI", "2 Kings", "2Kgs"),
    ("1CH", "1 Chronicles", "1Chr"), ("2CH", "2 Chronicles", "2Chr"),
    ("EZR", "Ezra", "Ezr"), ("NEH", "Nehemiah", "Neh"),
    ("EST", "Esther", "Esth"), ("JOB", "Job", "Jb"),
    ("PSA", "Psalms", "Ps"), ("PRO", "Proverbs", "Prov"),
    ("ECC", "Ecclesiastes", "Eccl"), ("SNG", "Song of Solomon", "Song"),
    ("ISA", "Isaiah", "Isa"), ("JER", "Jeremiah", "Jer"),
    ("LAM", "Lamentations", "Lam"), ("EZK", "Ezekiel", "Ezek"),
    ("DAN", "Daniel", "Dan"), ("HOS", "Hosea", "Hos"),
    ("JOL", "Joel", "Joel"), ("AMO", "Amos", "Am"),
    ("OBA", "Obadiah", "Obad"), ("JON", "Jonah", "Jon"),
    ("MIC", "Micah", "Mic"), ("NAM", "Nahum", "Nah"),
    ("HAB", "Habakkuk", "Hab"), ("ZEP", "Zephaniah", "Zeph"),
    ("HAG", "Haggai", "Hag"), ("ZEC", "Zechariah", "Zech"),
    ("MAL", "Malachi", "Mal"),
    ("MAT", "Matthew", "Matt"), ("MRK", "Mark", "Mk"),
    ("LUK", "Luke", "Lk"), ("JHN", "John", "Jn"),
    ("ACT", "Acts", "Acts"), ("ROM", "Romans", "Rom"),
    ("1CO", "1 Corinthians", "1Cor"), ("2CO", "2 Corinthians", "2Cor"),
    ("GAL", "Galatians", "Gal"), ("EPH", "Ephesians", "Eph"),
    ("PHP", "Philippians", "Phil"), ("COL", "Colossians", "Col"),
    ("1TH", "1 Thessalonians", "1Thess"), ("2TH", "2 Thessalonians", "2Thess"),
    ("1TI", "1 Timothy", "1Tim"), ("2TI", "2 Timothy", "2Tim"),
    ("TIT", "Titus", "Tit"), ("PHM", "Philemon", "Phlm"),
    ("HEB", "Hebrews", "Heb"), ("JAS", "James", "Jas"),
    ("1PE", "1 Peter", "1Pet"), ("2PE", "2 Peter", "2Pet"),
    ("1JN", "1 John", "1Jn"), ("2JN", "2 John", "2Jn"),
    ("3JN", "3 John", "3Jn"), ("JUD", "Jude", "Jude"),
    ("REV", "Revelation", "Rev"),
]

# Extra spellings people commonly type (add your own, e.g. "juan": "JHN")
EXTRA_NAMES = {"psalm": "PSA", "songofsongs": "SNG", "revelations": "REV"}


def normalize(name):
    """'1 John' / '1john' / '1. John' all become '1john'."""
    return re.sub(r"[\s.]", "", name.lower())


# Lookup tables built once at startup
BOOK_LOOKUP = dict(EXTRA_NAMES)          # normalized name -> book code
CODE_TO_NAME = {}                        # book code -> display name
for code, full_name, abbreviation in BOOKS:
    BOOK_LOOKUP[normalize(full_name)] = code
    BOOK_LOOKUP[normalize(abbreviation)] = code
    CODE_TO_NAME[code] = full_name


# =====================================================================
# SECTION 3: REFERENCE PARSER
# "John 3:16-18" -> ("JHN", 3, 16, 18)
# Returns None if the format is wrong, or code=None if the book is
# unknown.
# =====================================================================
def parse_reference(text):
    match = re.match(r"^(.+?)\s+(\d+):(\d+)(?:-(\d+))?$", text.strip())
    if not match:
        return None

    book, chapter, start, end = match.groups()
    code = BOOK_LOOKUP.get(normalize(book))
    return code, int(chapter), int(start), int(end or start)


def build_passage_id(code, chapter, start, end):
    """API.Bible passage IDs look like JHN.3.16 or JHN.3.16-JHN.3.18"""
    if start == end:
        return f"{code}.{chapter}.{start}"
    return f"{code}.{chapter}.{start}-{code}.{chapter}.{end}"


# =====================================================================
# SECTION 4: API CALLS
# Asks API.Bible for a passage in one translation.
# Returns (text, copyright notice).
# =====================================================================
def fetch_passage(bible_id, passage_id):
    url = f"{API_URL}/bibles/{bible_id}/passages/{passage_id}"
    params = {
        "content-type": "text",          # plain text, not HTML
        "include-notes": "false",
        "include-titles": "false",
        "include-chapter-numbers": "false",
        "include-verse-numbers": "true",
    }
    response = requests.get(
        url, headers={"api-key": API_KEY}, params=params, timeout=10
    )
    response.raise_for_status()          # raise an error for 401, 404, etc.

    data = response.json()["data"]
    return data["content"].strip(), data.get("copyright", "")


def describe_http_error(error):
    # After that, parts alternate: number, text, number, text, ...
    for i in range(1, len(parts), 2):
        label = parts[i]
        verses.append({
            "number": label,
            "key": label.split("-")[0],   # "16-17" matches on "16"
            "text": parts[i + 1].strip(),
        })
    return verses

    """Turn an HTTP error into a message a person can act on."""
    status = error.response.status_code
    if status in (401, 403):
        return ("API key rejected, or this Bible is not enabled for your "
                "key. Check config.json and your API.Bible dashboard.")
    if status == 404:
        return "Passage not found. Check the book, chapter, and verse."
    if status == 429:
        return "Too many requests. Wait a moment and try again."
    return f"API.Bible returned error {status}."

def split_verses(text):
    """Split API text like '[16] For God... [17] For God did not...'
    into a list of verses the web page can display one by one.

    Each verse is {"number": "16", "key": "16", "text": "..."}.
    The key is the first verse number, used to match the same verse
    in the English and Tagalog panes.
    """
    parts = re.split(r"\[(\d+(?:-\d+)?)\]", text)
    verses = []

    # parts[0] is any text that appears before the first [number]
    if parts[0].strip():
        verses.append({"number": "", "key": "", "text": parts[0].strip()})

    # After that, parts alternate: number, text, number, text, ...
    for i in range(1, len(parts), 2):
        label = parts[i]
        verses.append({
            "number": label,
            "key": label.split("-")[0],   # "16-17" matches on "16"
            "text": parts[i + 1].strip(),
        })
    return verses

# =====================================================================
# SECTION 5: LOOKUP (used by the web app)
# Takes what the user typed and returns a dictionary the web page can
# display: either {"error": ...} or the reference plus both panes.
# =====================================================================
def get_both(reference_text):
    ref = parse_reference(reference_text)

    if ref is None:
        return {"error": "Invalid format. Try: John 3:16 or Genesis 1:1-3"}

    code, chapter, start, end = ref

    if code is None:
        return {"error": "Unknown book. Try the English name, e.g. John or 1 John."}
    if end < start:
        return {"error": "The ending verse must not be smaller than the starting verse."}

    passage_id = build_passage_id(code, chapter, start, end)

    # A readable title such as "John 3:16-18"
    title = f"{CODE_TO_NAME[code]} {chapter}:{start}"
    if end != start:
        title += f"-{end}"

    result = {"reference": title}

    # Fetch each translation separately so one failure doesn't hide the other
    panes = (
        ("english", ENGLISH_ID, ENGLISH_LABEL),
        ("tagalog", TAGALOG_ID, TAGALOG_LABEL),
    )
    for key, bible_id, label in panes:
        pane = {"label": label}
        try:
            pane["text"], pane["copyright"] = fetch_passage(bible_id, passage_id)
            pane["verses"] = split_verses(pane["text"])
        except requests.exceptions.HTTPError as error:
            pane["error"] = describe_http_error(error)
        except requests.exceptions.RequestException:
            pane["error"] = "Could not reach API.Bible. Check your internet."
            
        result[key] = pane

    return result
