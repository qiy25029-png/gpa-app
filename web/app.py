"""绩点计算器 · 网页版后端（Flask）

本地运行:  python web/app.py   ->  http://127.0.0.1:8000
手机在同一个 WiFi 下访问 http://<电脑IP>:8000
部署到云（可选）: gunicorn "web.app:app" --bind 0.0.0.0:$PORT
设了环境变量 APP_PASSWORD 后打开需要输入口令。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from flask import Flask, jsonify, render_template, request, session, redirect, Response

from core import store, calc
from core.normalize import norm_items

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or "gpa-local-secret-key"
PASSWORD = os.environ.get("APP_PASSWORD") or ""


def build_state(st):
    courses = []
    for c in st["courses"]:
        d = dict(c)
        d["calc"] = calc.calc_course(c)
        courses.append(d)
    return {"courses": courses, "summary": calc.summarize(st["courses"])}


@app.before_request
def gate():
    if not PASSWORD:
        return None
    if request.path.startswith("/static") or request.path == "/login":
        return None
    if session.get("ok"):
        return None
    if request.path.startswith("/api"):
        return jsonify({"error": "unauthorized"}), 401
    return redirect("/login")


@app.get("/login")
def login_page():
    return (
        "<!doctype html><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>请输入口令</title>"
        "<div style='font-family:system-ui;padding:32px'>"
        "<h2>绩点计算器</h2>"
        "<form method='post'>"
        "<input type='password' name='pw' placeholder='口令' "
        "style='font-size:16px;padding:8px;width:180px'> "
        "<button type='submit' style='font-size:16px;padding:8px 16px'>进入</button>"
        "</form></div>"
    )


@app.post("/login")
def login_submit():
    if (request.form.get("pw") or "") == PASSWORD:
        session["ok"] = True
        return redirect("/")
    return redirect("/login")


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/state")
def api_state():
    return jsonify(build_state(store.load()))


@app.post("/api/course/<cid>")
def api_update(cid):
    st = store.load()
    course = next((c for c in st["courses"] if c["id"] == cid), None)
    if course is None:
        return jsonify({"error": "course not found"}), 404
    data = request.get_json(silent=True) or {}
    if "included" in data:
        course["included"] = bool(data["included"])
    if "locked" in data:
        course["locked"] = bool(data["locked"])
    if "items" in data:
        course["items"] = norm_items(data["items"])
    if "name" in data and data["name"]:
        course["name"] = str(data["name"])[:40]
    if "credit" in data and data["credit"] not in (None, ""):
        try:
            course["credit"] = max(0.0, min(30.0, float(data["credit"])))
        except ValueError:
            pass
    store.save(st)
    return jsonify(build_state(st))


@app.get("/api/export")
def api_export():
    st = store.load()
    body = __import__("json").dumps(st, ensure_ascii=False, indent=1)
    return Response(
        body,
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=gpa-data.json"},
    )


@app.post("/api/import")
def api_import():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("courses"), list):
        return jsonify({"error": "文件格式不对"}), 400
    for c in data["courses"]:
        c["items"] = norm_items(c.get("items") or [])
        c.setdefault("included", True)
        c.setdefault("locked", False)
    store.save(data)
    return jsonify(build_state(data))


@app.post("/api/reset")
def api_reset():
    st = store.default_state()
    store.save(st)
    return jsonify(build_state(st))


if __name__ == "__main__":
    port = int(os.environ.get("PORT") or 8000)
    print(f"\n  绩点计算器已启动：http://127.0.0.1:{port}")
    print("  手机访问：手机和电脑连同一个 WiFi，浏览器打开 http://<电脑IP>:%d\n" % port)
    app.run(host="0.0.0.0", port=port, debug=False)
