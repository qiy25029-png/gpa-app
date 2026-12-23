"""JSON 存储：data/data.json，每次保存前自动备份。"""
import json, os, shutil, datetime, tempfile
from .seed import build_seed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("GPA_DATA_DIR") or os.path.join(ROOT, "data")
DATA_FILE = os.path.join(DATA_DIR, "data.json")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
KEEP_BACKUPS = 40


def _ensure():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)


def default_state():
    return {"version": 1, "courses": build_seed()}


def load():
    _ensure()
    if not os.path.exists(DATA_FILE):
        st = default_state()
        save(st)
        return st
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        st = json.load(f)
    st.setdefault("version", 1)
    st.setdefault("courses", [])
    return st


def save(state):
    _ensure()
    if os.path.exists(DATA_FILE):
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        try:
            shutil.copy2(DATA_FILE, os.path.join(BACKUP_DIR, f"data-{ts}.json"))
        except Exception:
            pass
        olds = sorted(f for f in os.listdir(BACKUP_DIR) if f.startswith("data-"))
        for f in olds[:-KEEP_BACKUPS]:
            try:
                os.remove(os.path.join(BACKUP_DIR, f))
            except Exception:
                pass
    fd, tmp = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, DATA_FILE)
