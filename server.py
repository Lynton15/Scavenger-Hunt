from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import tempfile
import sys
import os

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})


@app.route("/run", methods=["POST", "OPTIONS"])
def run_code():

    if request.method == "OPTIONS":
        return jsonify({"status": "ok"}), 200

    data = request.get_json(silent=True)
    print("RAW JSON:", data)

    if not data or "code" not in data:
        return jsonify({"output": "Error: No code received"}), 400

    code = data["code"]

    # create temp python file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as f:
        f.write(code)
        f.flush()
        file_path = f.name

    try:
        result = subprocess.run(
            [sys.executable, file_path],
            capture_output=True,
            text=True,
            timeout=5
        )
        output = result.stdout + result.stderr
    except Exception as e:
        output = str(e)

    # cleanup
    try:
        os.remove(file_path)
    except:
        pass

    return jsonify({"output": output})
    

if __name__ == "__main__":
    app.run(port=5000, debug=True)
