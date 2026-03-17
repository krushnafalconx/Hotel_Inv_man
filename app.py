"""
app.py
Flask server — now returns downloadable Excel instead of JSON
"""

import io
from flask import Flask, request, send_file, render_template, jsonify

from processor import process_file
from excel_exporter import build_excel

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    f = request.files["file"]

    if f.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    try:
        print("Reading uploaded Excel...")

        file_bytes = io.BytesIO(f.read())

        # PROCESS INVENTORY
        result = process_file(file_bytes)

        print("Classification complete. Building output Excel...")

        # BUILD OUTPUT EXCEL
        excel_file = build_excel(result["categories"])

        print("Sending file to browser...")

        return send_file(
            excel_file,
            as_attachment=True,
            download_name="Structured_Inventory.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)