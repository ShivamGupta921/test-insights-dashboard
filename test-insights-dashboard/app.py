from flask import Flask, request, jsonify, render_template, send_from_directory
import os, json, sqlite3, datetime
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(BASE_DIR, "db.sqlite")
ALLOWED_EXT = {"json"}

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS test_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project TEXT NOT NULL,
        module TEXT,
        total INTEGER,
        passed INTEGER,
        failed INTEGER,
        skipped INTEGER,
        date TEXT,
        raw_json TEXT
    )
    """)
    conn.commit()
    conn.close()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXT

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if 'file' not in request.files:
        return jsonify({"error": "no file part"}), 400
    f = request.files['file']
    if f.filename == '':
        return jsonify({"error": "no selected file"}), 400
    if f and allowed_file(f.filename):
        filename = secure_filename(f.filename)
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        f.save(path)
        # parse and insert into DB
        with open(path, 'r', encoding='utf-8') as fh:
            try:
                data = json.load(fh)
            except Exception as e:
                return jsonify({"error": "invalid json", "detail": str(e)}), 400
        # expected keys: project, total, passed, failed, skipped, date (optional), module (optional)
        project = data.get("project", "Unknown Project")
        module = data.get("module", None)
        total = int(data.get("total", 0))
        passed = int(data.get("passed", 0))
        failed = int(data.get("failed", 0))
        skipped = int(data.get("skipped", 0))
        date = data.get("date", datetime.date.today().isoformat())
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
           INSERT INTO test_runs (project, module, total, passed, failed, skipped, date, raw_json)
           VALUES (?,?,?,?,?,?,?,?)
        """, (project, module, total, passed, failed, skipped, date, json.dumps(data)))
        conn.commit()
        conn.close()
        return jsonify({"status":"ok", "message": "file uploaded and stored"}), 201
    else:
        return jsonify({"error": "file type not allowed"}), 400

@app.route("/api/runs", methods=["GET"])
def api_runs():
    # returns aggregated data for frontend
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM test_runs ORDER BY date ASC, id ASC")
    rows = cur.fetchall()
    runs = [dict(r) for r in rows]
    conn.close()
    return jsonify({"runs": runs})

@app.route("/api/summary", methods=["GET"])
def api_summary():
    # overall summary and project-wise aggregation
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT SUM(total) as total, SUM(passed) as passed, SUM(failed) as failed, SUM(skipped) as skipped FROM test_runs")
    agg = cur.fetchone()
    if agg is None:
        summary = {"total":0,"passed":0,"failed":0,"skipped":0}
    else:
        summary = {k: (agg[k] if agg[k] is not None else 0) for k in agg.keys()}
    # per-project breakdown
    cur.execute("SELECT project, SUM(total) as total, SUM(passed) as passed, SUM(failed) as failed, SUM(skipped) as skipped FROM test_runs GROUP BY project")
    proj_rows = cur.fetchall()
    projects = [dict(r) for r in proj_rows]
    conn.close()
    return jsonify({"summary": summary, "projects": projects})

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
