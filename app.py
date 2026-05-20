from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime
import json
import os
import uuid

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "licenses.json")


def ensure_data_file():
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, ensure_ascii=False, indent=4)


def load_licenses():
    ensure_data_file()

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []


def save_licenses(licenses):
    ensure_data_file()

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(licenses, file, ensure_ascii=False, indent=4)


def to_int(value, default=0):
    try:
        if value in (None, ""):
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def days_left(expire_date):
    if not expire_date:
        return None

    try:
        end_date = datetime.strptime(expire_date, "%Y-%m-%d").date()
        today = datetime.today().date()
        return (end_date - today).days
    except ValueError:
        return None


def get_status(days):
    if days is None:
        return "unknown"

    if days < 0:
        return "expired"
    if days < 7:
        return "critical"
    if days < 30:
        return "high"
    if days < 60:
        return "warning"

    return "ok"


def enrich_license(license_item):
    item = dict(license_item)

    total = to_int(item.get("total"))
    used = to_int(item.get("used"))

    free = max(total - used, 0)
    utilization = round((used / total) * 100, 2) if total > 0 else 0

    days = days_left(item.get("expire_date"))

    item["total"] = total
    item["used"] = used
    item["free"] = free
    item["utilization"] = utilization
    item["days_left"] = days
    item["status"] = get_status(days)

    return item


@app.route("/")
def index():
    licenses = [enrich_license(item) for item in load_licenses()]
    licenses = sorted(licenses, key=lambda x: (x["days_left"] is None, x["days_left"] if x["days_left"] is not None else 999999))

    return render_template("index.html", licenses=licenses)


@app.route("/add", methods=["GET", "POST"])
def add_license():
    if request.method == "POST":
        licenses = load_licenses()

        new_license = {
            "id": str(uuid.uuid4()),
            "name": request.form.get("name", "").strip(),
            "type": request.form.get("type", "").strip(),
            "total": to_int(request.form.get("total")),
            "used": to_int(request.form.get("used")),
            "expire_date": request.form.get("expire_date", "").strip(),
            "owner": request.form.get("owner", "").strip(),
            "comment": request.form.get("comment", "").strip(),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        licenses.append(new_license)
        save_licenses(licenses)

        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/delete/<license_id>", methods=["POST"])
def delete_license(license_id):
    licenses = load_licenses()
    licenses = [item for item in licenses if item.get("id") != license_id]
    save_licenses(licenses)

    return redirect(url_for("index"))


@app.route("/api/licenses")
def api_licenses():
    licenses = [enrich_license(item) for item in load_licenses()]

    summary = {
        "count": len(licenses),
        "expired": len([item for item in licenses if item["status"] == "expired"]),
        "critical": len([item for item in licenses if item["status"] == "critical"]),
        "high": len([item for item in licenses if item["status"] == "high"]),
        "warning": len([item for item in licenses if item["status"] == "warning"]),
        "ok": len([item for item in licenses if item["status"] == "ok"]),
        "unknown": len([item for item in licenses if item["status"] == "unknown"]),
    }

    return jsonify({
        "status": "ok",
        "summary": summary,
        "licenses": licenses
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
