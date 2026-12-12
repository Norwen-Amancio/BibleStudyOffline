import json
import os
import requests

FOLDER = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(FOLDER, "config.json"), encoding="utf-8") as f:
    api_key = json.load(f)["api_key"]

# Basic checks on the key itself (the key is never printed)
print("Key length:", len(api_key))
print("Has leading/trailing spaces:", api_key != api_key.strip())
print("Still the placeholder:", "PASTE" in api_key.upper())
print()

response = requests.get(
    "https://rest.api.bible/v1/bibles",
    headers={"api-key": api_key.strip()},
    timeout=15,
)

print("Status:", response.status_code)
print("Content-Type:", response.headers.get("Content-Type"))

if response.status_code != 200:
    # Show what the server actually said
    print("Server said:", response.text[:400])
    raise SystemExit()

for bible in response.json()["data"]:
    language = bible.get("language", {}).get("id", "")
    label = f"{bible.get('abbreviation', '')} {bible.get('name', '')}"

    is_tagalog = (language in ("tgl", "fil")
                  or "TAGALOG" in label.upper()
                  or "SALITA" in label.upper())
    is_nkjv = "NKJV" in label.upper() or "NEW KING JAMES" in label.upper()

    if is_tagalog or is_nkjv:
        print(bible["id"], "|", bible.get("abbreviation"), "|", bible.get("name"))