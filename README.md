## Capgemini-Bots

Confidential.

### 🌎 Repository Structure
```
CapgeminiBots/
│
├── mod_2/                  # Shared modules (mail, report)
├── mod_4/                  # Bot4 modules (approve, inbox)
├── images/                 # Images used by the Streamlit app
├── venv/                   # Virtual environment (NOT ".venv")
├── .env                    # Environment variables (not versioned)
├── .gitignore
├── app.py                  # Streamlit UI to launch the bots
├── run_app.py              # Streamlit launcher used by PyInstaller
├── bot2.py                 # Bot2: checks report evidence / sent emails
├── bot4.py                 # Bot4: checks justification / approval emails
├── build.bat               # Builds the portable Windows package
└── requirements.txt
```

### ✨ Details

Confidential.

### 🚀 How to run locally
- Clone this repository:
  ```
  git clone https://github.com/arteaga7/control-2-2.git
  cd control-2-2
  ```
- Set virtual environment and install dependencies.

  For Windows:
  ```
  uv venv venv
  Set-ExecutionPolicy Unrestricted -Scope Process
  venv\Scripts\Activate.ps1
  uv pip install --link-mode=copy -r requirements.txt
  ```
  For Linux:
  ```
  uv venv venv
  source venv/bin/activate
  uv pip install -r requirements.txt
  ```
- Run "app.py":
  ```
  streamlit run app.py
  ```
  In development mode, `app.py` launches the bots as `python bot2.py` / `python bot4.py`.

### 📦 Portability (Windows executables)

The project can be packaged so it runs on any Windows laptop **without Python or uv installed**.

#### Build everything
From the project root (with `venv` created and `.env` present):
```
build.bat
```
`build.bat` performs the full build in one step:

| Step | Output | Mode |
|------|--------|------|
| 1. Streamlit app (`run_app.py` + `app.py` + `images/`) | `dist\CapgeminiBots\CapgeminiBots.exe` + `_internal\` | `--onedir` |
| 2. Bot2 (`bot2.py` + `mod_2`) | `dist\CapgeminiBots\bot2.exe` | `--onefile` |
| 3. Bot4 (`bot4.py` + `mod_2` + `mod_4`) | `dist\CapgeminiBots\bot4.exe` | `--onefile` |
| 4. Copy `.env` | `dist\CapgeminiBots\.env` | — |

So yes: Streamlit **is** packaged (`--collect-all streamlit --copy-metadata streamlit`), and both bots are compiled into the same folder.

> Building a single bot manually (e.g. only Bot2) is also possible:
> ```
> uv run pyinstaller --onefile --name bot2 --paths . --collect-all extract_msg bot2.py
> ```
> Without `--distpath`, the exe goes to `dist\bot2.exe`; copy it next to `CapgeminiBots.exe`.

#### Virtual environment name (`venv` vs `.venv`)
By default, `uv` looks for a virtual environment named **`.venv`**. This project uses **`venv`**, so `build.bat` sets:
```
set "VIRTUAL_ENV=%~dp0venv"
set "UV_PROJECT_ENVIRONMENT=%~dp0venv"
```
and calls `uv run --active ...` so `uv` uses `venv` instead of creating/searching `.venv`.
If you see an error like *"No virtual environment found"*, verify that `venv\Scripts\python.exe` exists (`uv venv venv`).

#### Distribution
Share the **entire** folder `dist\CapgeminiBots\` (zip it). Final layout:
```
CapgeminiBots/
├── _internal/            # Streamlit runtime, app.py, images (do not delete)
├── CapgeminiBots.exe     # Double-click to open the app
├── bot2.exe
├── bot4.exe
└── .env
```
Rules for it to work on another laptop:
- `CapgeminiBots.exe`, `bot2.exe`, `bot4.exe` and `.env` must stay in the **same folder** (the app and bots locate them via `sys.executable`).
- Do not move `CapgeminiBots.exe` out of the folder (it needs `_internal\`).
- The user must have the **Unilever SharePoint** folder synchronized locally (OneDrive) and select it in the app; `control_logs.txt` and the Excel results are written there.
- Windows SmartScreen/antivirus may warn about unsigned executables: use *More info → Run anyway* or request IT approval.
- Executables are built for Windows only; rebuild after any code change in `app.py`, `bot2.py`, `bot4.py`, `mod_2` or `mod_4`.
