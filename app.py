'''app.py (Flask): Simple app to select folders and some parameters to run bots.'''
import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

import tkinter as tk
from tkinter import filedialog
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template_string, request, send_from_directory

# Carpeta del .exe (al compilar) o del .py (en desarrollo)
if getattr(sys, "frozen", False):
    EXE_DIR = Path(sys.executable).resolve().parent
    BASE_DIR = Path(getattr(sys, "_MEIPASS", EXE_DIR))   # imágenes empaquetadas
else:
    EXE_DIR = Path(__file__).resolve().parent
    BASE_DIR = EXE_DIR
load_dotenv(EXE_DIR / ".env")

PAGE_TITLE = "Capgemini-Bots"
CONTROLS = ['OTB C2.2', 'OTB C3.2', 'OTB C5.2']
MONTHS = ['7. Julio', '8. Agosto', '9. Septiembre', '10. Octubre']
BOTS = ['Bot2', 'Bot4']
HOST, PORT = "127.0.0.1", 8501

app = Flask(__name__)
STATE = {"folder": None}          # equivalente a st.session_state (app local, 1 usuario)
TK_LOCK = threading.Lock()


def get_root(path: str | Path, folder: str = "Unilever") -> Path | None:
    parts = Path(path).parts
    return Path(*parts[:parts.index(folder) + 1]) if folder in parts else None


HTML = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{{ title }}</title>
<link rel="icon" href="/images/unilever.png">
<style>
  body{font-family:Segoe UI,Arial,sans-serif;margin:0;padding:2rem 4rem;color:#262730}
  h1{margin-top:0} h2{border-bottom:1px solid #ccc;padding-bottom:.3rem}
  button{padding:.5rem 1rem;border:1px solid #ccc;border-radius:6px;background:#fff;cursor:pointer}
  button:hover{border-color:#ff4b4b;color:#ff4b4b} button:disabled{opacity:.5;cursor:wait}
  .row{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem}
  select{width:100%;padding:.5rem;border-radius:6px;border:1px solid #ccc}
  label{display:block;font-size:.9rem;margin-bottom:.3rem}
  pre{background:#f0f2f6;padding:1rem;border-radius:6px;white-space:pre-wrap;max-height:400px;overflow:auto}
  .error{background:#ffe5e5;color:#7d1a1a;padding:.7rem;border-radius:6px}
  .success{background:#e3f6e8;color:#1a5d2c;padding:.7rem;border-radius:6px}
  .info{background:#e8f0fe;color:#1a3d7d;padding:.7rem;border-radius:6px}
  details{border:1px solid #ddd;border-radius:6px;padding:.7rem;margin:1rem 0}
  details img{width:100%}
</style>
</head>
<body>
<h1>{{ title }}</h1>

<button type="button" id="btnFolder">Select Unilever SharePoint</button>
<p id="folder">{{ folder or "No folder selected" }}</p>
<div id="folderMsg"></div>

<details>
  <summary>Clic here to show more details about Unilever SharePoint folder</summary>
  <p><b>Note:</b> Unilever SharePoint is the syncronized folder for capgemini bots and it should contain the following folders:</p>
  <img src="/images/sharepoint.png" alt="Image 1"><p style="text-align:center;color:#888">Image 1</p>
</details>

<h2>Select</h2>
<div class="row">
  <div><label for="control">Control</label><select id="control">{% for o in controls %}<option>{{ o }}</option>{% endfor %}</select></div>
  <div><label for="month">Month</label><select id="month">{% for o in months %}<option>{{ o }}</option>{% endfor %}</select></div>
  <div><label for="bot">Bot</label><select id="bot">{% for o in bots %}<option>{{ o }}</option>{% endfor %}</select></div>
</div>

<h2>Run</h2>
<button type="button" id="btnRun">Run Bot2</button>
<div id="output"></div>

<script>
const $ = id => document.getElementById(id);
const esc = s => s.replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
$("bot").addEventListener("change", () => $("btnRun").textContent = "Run " + $("bot").value);

$("btnFolder").addEventListener("click", async () => {
  $("btnFolder").disabled = true; $("folderMsg").innerHTML = "";
  const r = await (await fetch("/select_folder", {method: "POST"})).json();
  $("btnFolder").disabled = false;
  if (r.error) $("folderMsg").innerHTML = `<div class="error">${esc(r.error)}</div>`;
  $("folder").textContent = r.folder || "No folder selected";
});

$("btnRun").addEventListener("click", async () => {
  const bot = $("bot").value, out = $("output");
  out.innerHTML = (bot === "Bot4" ? '<p>Verifying inbox, please wait a few seconds...</p>' : '')
                + `<div class="info">Running ${bot}...</div>`;
  $("btnRun").disabled = true;
  try {
    const r = await (await fetch("/run", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({control: $("control").value, month: $("month").value, bot})})).json();
    let html = "";
    if (r.error) html = `<div class="error">${esc(r.error)}</div>`;
    else {
      html = `<pre>${esc(r.stdout || "(no output)")}</pre>`;
      html += r.returncode !== 0
        ? `<div class="error">The bot finished with errors:</div><pre>${esc(r.stderr || "")}</pre>`
        : `<div class="success">${bot} finished successfully.</div>`;
    }
    out.innerHTML = html;
  } catch (e) {
    out.innerHTML = `<div class="error">${esc(String(e))}</div>`;
  } finally { $("btnRun").disabled = false; }
});
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML, title=PAGE_TITLE, folder=STATE["folder"],
                                  controls=CONTROLS, months=MONTHS, bots=BOTS)


@app.route("/images/<path:name>")
def images(name):
    return send_from_directory(BASE_DIR / "images", name)


@app.post("/select_folder")
def select_folder():
    with TK_LOCK:                      # un solo diálogo a la vez
        root = tk.Tk()
        root.withdraw()
        root.wm_attributes("-topmost", 1)
        ruta = filedialog.askdirectory(master=root)
        root.destroy()
    if not ruta:                       # "" si el usuario cancela
        return jsonify(folder=STATE["folder"])
    unilever = get_root(ruta)
    if unilever:
        STATE["folder"] = unilever.as_posix()
        return jsonify(folder=STATE["folder"])
    STATE["folder"] = None
    return jsonify(folder=None, error="Folder does not belong to 'Unilever SharePoint'")


@app.post("/run")
def run_bot():
    data = request.get_json(force=True)
    control, month, bot = data.get("control"), data.get("month"), data.get("bot")
    if control not in CONTROLS or month not in MONTHS or bot not in BOTS:
        return jsonify(error="Invalid parameters.")

    folder = STATE["folder"]
    if not folder:
        return jsonify(error="Select the Unilever SharePoint folder first.")
    unilever_path = Path(folder)

    if getattr(sys, "frozen", False):          # compilado → llama bot2.exe / bot4.exe
        script = EXE_DIR / f"{bot.lower()}.exe"
        cmd = [str(script)]
    else:                                      # desarrollo → python bot2.py
        script = EXE_DIR / f"{bot.lower()}.py"
        cmd = [sys.executable, str(script)]

    if not unilever_path.is_dir():
        return jsonify(error=f"Folder not found: {unilever_path}")
    if not script.is_file():
        return jsonify(error=f"Script not found: {script}")

    cmd += ["--month", month, "--control", control,
            "--unilever_path", str(unilever_path), "--bot", bot]
    result = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return jsonify(stdout=result.stdout, stderr=result.stderr, returncode=result.returncode)


if __name__ == "__main__":
    threading.Timer(1.0, lambda: webbrowser.open(f"http://{HOST}:{PORT}")).start()
    app.run(host=HOST, port=PORT, debug=False, threaded=True)
