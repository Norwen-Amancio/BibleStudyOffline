# =====================================================================
# BIBLE STUDY WEB APP
# Run with:  py app.py
# Then open: http://127.0.0.1:5000
# =====================================================================
from flask import Flask, jsonify, render_template, request

import bible_core      # config, parser, API.Bible calls
import history_store   # saved search history

app = Flask(__name__)


# The main page. Flask looks for templates/index.html
@app.route("/")
def index():
    return render_template(
        "index.html",
        english_label=bible_core.ENGLISH_LABEL,
        tagalog_label=bible_core.TAGALOG_LABEL,
    )


# Look up a passage, e.g. /api/passage?ref=John 3:16
@app.route("/api/passage")
def passage():
    result = bible_core.get_both(request.args.get("ref", ""))

    # Save to history only when the lookup worked: the input was valid
    # and at least one translation returned text.
    if "error" not in result:
        got_text = any("text" in result[key] for key in ("english", "tagalog"))
        if got_text:
            history_store.add(result["reference"])

    return jsonify(result)


# Return the saved history (newest first)
@app.route("/api/history")
def history_list():
    return jsonify(history_store.load())


# Delete one history entry. The page sends {"ref": ..., "date": ...}
@app.route("/api/history/delete", methods=["POST"])
def history_delete():
    data = request.get_json(silent=True) or {}
    history_store.remove(data.get("ref", ""), data.get("date", ""))
    return jsonify(history_store.load())


# Delete the whole history
@app.route("/api/history/clear", methods=["POST"])
def history_clear():
    history_store.clear()
    return jsonify([])


if __name__ == "__main__":
    # 127.0.0.1 means only THIS computer can open the site.
    app.run(host="127.0.0.1", port=5000, debug=True)