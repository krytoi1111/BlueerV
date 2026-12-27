import json, os, threading, urllib.request, datetime
import tkinter as tk
from pathlib import Path

REPO = "ТВОЙ_НИК/meteor-client"   # твой репозиторий с релизом
MC, LOADER = "1.21.1", "0.16.14"
ROOT = Path(os.environ.get("APPDATA", str(Path.home()))) / ".minecraft"
GAME = ROOT / "blueerv"
BG, SIDE, CARD, BLUE, WHITE, GRAY = "#0b0e14", "#11151d", "#171c27", "#2f6bff", "#ffffff", "#8a93a6"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "BlueerV"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def install(status):
    profiles = ROOT / "launcher_profiles.json"
    if not profiles.exists():
        raise RuntimeError("Сначала один раз запусти официальный лаунчер Minecraft")
    status("Ставлю Fabric...")
    raw = get(f"https://meta.fabricmc.net/v2/versions/loader/{MC}/{LOADER}/profile/json")
    vid = json.loads(raw)["id"]
    folder = ROOT / "versions" / vid
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{vid}.json").write_bytes(raw)
    status("Скачиваю BlueerV...")
    release = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest"))
    asset = next(a for a in release["assets"] if a["name"].endswith(".jar")
                 and "sources" not in a["name"] and "javadoc" not in a["name"])
    data = get(asset["browser_download_url"])
    mods = GAME / "mods"
    mods.mkdir(parents=True, exist_ok=True)
    (mods / "blueerv.jar").write_bytes(data)
    cfg = json.loads(profiles.read_text(encoding="utf-8"))
    now = datetime.datetime.utcnow().isoformat() + "Z"
    cfg.setdefault("profiles", {})["blueerv"] = {
        "name": "BlueerV", "type": "custom", "lastVersionId": vid,
        "gameDir": str(GAME), "created": now, "lastUsed": now}
    profiles.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    status("Готово! Открой лаунчер Minecraft и выбери профиль BlueerV")

app = tk.Tk()
app.title("BlueerV")
app.geometry("900x540")
app.resizable(False, False)
c = tk.Canvas(app, width=900, height=540, bg=BG, highlightthickness=0)
c.pack()

def box(x1, y1, x2, y2, color, r=14):
    p = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r, x2,y2-r, x2,y2, x2-r,y2, x1+r,y2, x1,y2, x1,y2-r, x1,y1+r, x1,y1]
    return c.create_polygon(p, smooth=True, fill=color)

def text(x, y, s, size=11, color=WHITE, bold=False, **kw):
    return c.create_text(x, y, text=s, fill=color, anchor="w",
                         font=("Segoe UI", size, "bold" if bold else "normal"), **kw)

c.create_rectangle(0, 0, 190, 540, fill=SIDE, outline="")
text(24, 32, "BlueerV", 18, BLUE, True)
box(14, 75, 176, 115, BLUE)
text(34, 95, "Главная", bold=True)

box(205, 20, 880, 280, "#14244d")
for i in range(6):   # декоративные кристаллы
    x = 640 + i * 38
    c.create_polygon(x, 280, x+22, 90 + (i % 3) * 45, x+44, 280,
                     fill=("#2f6bff", "#5c8cff", "#1f48b0")[i % 3])
text(235, 70, "Добро пожаловать", 26, bold=True)
text(235, 112, "в BlueerV", 26, BLUE, True)
text(235, 150, f"Minecraft {MC} • Fabric", color=GRAY)

state = text(235, 255, "", color=WHITE)
busy = False

def status(s):
    app.after(0, lambda: c.itemconfig(state, text=s))

def work():
    global busy
    try:
        install(status)
    except Exception as e:
        status(f"Ошибка: {e}")
    busy = False

def click(_):
    global busy
    if not busy:
        busy = True
        threading.Thread(target=work, daemon=True).start()

for item in (box(235, 185, 425, 232, BLUE), text(268, 208, "УСТАНОВИТЬ", 13, bold=True)):
    c.tag_addtag("play", "withtag", item)
c.tag_bind("play", "<Button-1>", click)

for x, title, body in ((205, "Новости", "Первая версия лаунчера BlueerV"),
                       (548, "О клиенте", "Основан на Meteor Client (GPL-3.0)")):
    box(x, 298, x+332, 520, CARD)
    text(x+20, 325, title, 14, bold=True)
    box(x+16, 350, x+316, 420, SIDE)
    text(x+30, 385, body, color=GRAY)
app.mainloop()
