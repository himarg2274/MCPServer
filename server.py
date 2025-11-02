# server.py
from flask import Flask, request, jsonify, send_from_directory
import re
import os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"txt", "log", "csv", "py", "md"}

app = Flask(__name__, static_folder="static")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def search_in_file(filepath, keyword, use_regex=False, ignore_case=True, context=0):
    results = []
    flags = re.IGNORECASE if ignore_case else 0
    pattern = keyword if use_regex else re.escape(keyword)
    regex = re.compile(pattern, flags)
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    for idx, line in enumerate(lines, start=1):
        if regex.search(line):
            # include optional context lines
            start = max(0, idx - 1 - context)
            end = min(len(lines), idx - 1 + context + 1)
            context_block = "".join(lines[start:end])
            results.append({
                "line_number": idx,
                "line": line.rstrip("\n"),
                "context": context_block
            })
    return results

@app.route("/api/search", methods=["POST"])
def api_search():
    # Accept file upload OR a server file path (for local testing)
    if "file" not in request.files:
        return jsonify({"error":"No file part. Please upload a file as 'file'."}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error":"No selected file"}), 400
    if not allowed_file(file.filename):
        return jsonify({"error":"File type not allowed. Allowed: "+", ".join(sorted(ALLOWED_EXTENSIONS))}), 400

    filename = secure_filename(file.filename)
    saved_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(saved_path)

    keyword = request.form.get("keyword", "")
    if not keyword:
        return jsonify({"error":"Provide 'keyword' in form data."}), 400
    use_regex = request.form.get("regex", "false").lower() in ("1","true","yes")
    ignore_case = request.form.get("ignore_case", "true").lower() in ("1","true","yes")
    try:
        context = int(request.form.get("context", "0"))
    except ValueError:
        context = 0

    try:
        matches = search_in_file(saved_path, keyword, use_regex=use_regex, ignore_case=ignore_case, context=context)
    except re.error as e:
        return jsonify({"error": "Invalid regex: " + str(e)}), 400

    return jsonify({
        "filename": filename,
        "keyword": keyword,
        "matches_count": len(matches),
        "matches": matches
    })

@app.route("/inspector")
def inspector():
    return send_from_directory(app.static_folder, "inspector.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
