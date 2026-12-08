# VIKASIT AI

A Windows-based voice and chat desktop assistant built with Python, Eel (HTML/CSS/JS frontend in Microsoft Edge app mode), OpenCV live face authentication, Porcupine hotword detection, Google Speech Recognition, `pyttsx3` text-to-speech, SQLite, ADB mobile automation, and the Gemini API.

---

## Project Structure

```text
jarvis-AI/
├── run.py                  # Main launcher (starts GUI/assistant + ADB setup + hotword listener)
├── main.py                 # Eel web server, Edge app launcher, and startup face auth flow
├── device.bat              # Connects Android device over ADB / Wi-Fi (port 5555)
├── jarvis.db               # SQLite database (sys_command, web_command, contacts, info)
├── contacts.csv            # Contact data CSV
├── .venv/                  # Primary Python 3.13 virtual environment (dependencies installed here)
├── envjarvis/              # Secondary empty virtual environment (pip/setuptools only)
├── engine/
│   ├── config.py           # ASSISTANT_NAME and Gemini API key (LLM_KEY)
│   ├── command.py          # Speech recognition, TTS (speak), and command routing (allCommands)
│   ├── features.py         # App/web opening, YouTube, hotword, WhatsApp, ADB calls/SMS, Gemini, DB CRUD
│   ├── helper.py           # Regex helpers, ADB input helpers, markdown-to-text conversion
│   ├── db.py               # Ad-hoc SQLite setup/insert helper script
│   └── auth/
│       ├── haarcascade_frontalface_default.xml
│       ├── sample.py       # Captures webcam face images into engine/auth/samples/
│       ├── trainer.py      # Trains LBPH model and writes engine/auth/trainer/trainer.yml
│       ├── recoganize.py   # Runs live webcam face authentication (AuthenticateFace)
│       ├── samples/        # Captured grayscale face images (face.<id>.<count>.jpg)
│       └── trainer/        # Trained face recognizer file (trainer.yml)
└── www/
    ├── index.html          # Assistant HUD, SiriWave, chat offcanvas, and Settings modal
    ├── main.js             # Eel startup call, mic/chat handlers, Win+J shortcut, Settings UI CRUD
    ├── controller.js       # JS functions exposed to Python (animations, chat bubbles, hood toggle)
    ├── script.js           # Particle sphere canvas animation
    ├── style.css           # UI styling
    └── assets/             # Startup sound (start_sound.mp3), logo.ico, and textillate vendor files
```

---

## Prerequisites

- **OS:** Windows (required for `pyttsx3` `sapi5`, `msedge.exe`, `device.bat`, `os.startfile`, and `cv2.CAP_DSHOW`).
- **Python Environment:** Python 3.13 via the existing `.venv` virtual environment (contains `Eel`, `google-genai`, `opencv-contrib-python`, `pvporcupine`, `PyAudio`, `PyAutoGUI`, `pyttsx3`, `SpeechRecognition`, `pywhatkit`, `pywikihow`, `playsound2`, `markdown2`, `beautifulsoup4`, `requests`, `pillow`, `numpy`).
- **Hardware:**
  - **Webcam** (required for startup face authentication).
  - **Microphone & Speakers** (required for voice commands, hotword detection, and TTS).
- **Software & Network:**
  - **Microsoft Edge** (`msedge.exe`) installed for the app window UI.
  - **Internet connection** (for Google Speech Recognition, Gemini API, YouTube/WikiHow/Google, `ipinfo.io`, and Bootstrap/CDN assets in `www/index.html`).
  - **Optional — WhatsApp Desktop:** Needed for WhatsApp message/call/video-call automation (`whatsapp://` URI scheme).
  - **Optional — Android ADB (`C:\platform-tools\adb.exe`):** Needed only if using Android phone calls/SMS via `device.bat`.

---

## Configuration Before Running

1. **API Key & Assistant Name (`engine/config.py` + `.env`):**
   - `ASSISTANT_NAME` defaults to `"vikasit"`.
   - Copy `.env.example` to `.env` and set `GEMINI_API_KEY=your_key_here` (`.env` is gitignored so your key is never pushed to GitHub).
2. **Android ADB Device (`device.bat` — optional):**
   - Copy `device.example.bat` to `device.bat` (gitignored) and update `DEVICE_IP` and `ADB_PATH` if you use Android ADB over Wi-Fi.
   - `run.py` starts `device.bat` in the background so startup and face authentication never freeze if no phone is attached.

---

## How to Run

### 1. Open PowerShell in the project folder and activate `.venv`

```powershell
cd D:\Daily-project\jarvis-AI
.\.venv\Scripts\Activate.ps1
```

> If PowerShell blocks script execution, run:
> ```powershell
> Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
> .\.venv\Scripts\Activate.ps1
> ```
> Alternatively, you can run directly without activating: `.\.venv\Scripts\python.exe run.py`.

### 2. Start the Assistant

```powershell
python run.py
```

> **Note:** Run `run.py` rather than `python main.py`. `main.py` defines `start()` without a `__main__` entrypoint, so `python main.py` exits immediately without starting the server.

---

## How the Startup & Runtime Process Works

When you run `python run.py`, the application executes two parallel processes:

1. **Process 1 (`startJarvis` -> `main.start()`):**
   - Initializes Eel serving `www/` on `http://localhost:8000`.
   - Plays `www/assets/audio/start_sound.mp3`.
   - Launches Microsoft Edge in app mode (`msedge.exe --app="http://localhost:8000/index.html"`).
   - Once `www/index.html` loads, `www/main.js` calls `eel.init()()` which runs:
     1. `device.bat` (attempts ADB connection).
     2. Hides the loader animation and opens the Face Authentication screen (`#FaceAuth`).
     3. Speaks `"Ready for Face Authentication"` and calls `recoganize.AuthenticateFace()`.
     4. Opens the webcam (`cv2.VideoCapture(0, cv2.CAP_DSHOW)`), compares faces against `engine/auth/trainer/trainer.yml`, and closes the camera window once recognized (or when pressing `ESC`).
     5. If authenticated (`flag == 1`), greets `"Hello,Welcome Mam, How can I help you ?"`, transitions to the main particle orb UI (`#Oval`), and plays the startup sound.
2. **Process 2 (`listenHotword` -> `engine.features.hotword()`):**
   - After `device.bat` finishes in `run.py`, a background process continuously listens to the microphone via `pvporcupine` for the wake words **`"jarvis"`** or **`"alexa"`**.
   - When detected, it simulates pressing `Win + J` via `pyautogui`, which triggers `doc_keyUp` in `www/main.js` to switch to the SiriWave UI and call `eel.allCommands()()`.
3. **Command Execution (`engine.command.allCommands`):**
   - Can be triggered by clicking the **Mic button**, pressing **`Win + J`** / saying the hotword, or typing in the **chatbox** and pressing **Enter** / **Send**.
   - Voice input is captured via `speech_recognition` (`recognize_google(..., language='en-in')`) and routed to:
     - **App / Website launch:** `"open <name>"` -> checks `sys_command` table, then `web_command` table, then falls back to Windows `start <name>`.
     - **YouTube playback:** `"play <query> on youtube"` -> opens and plays via `pywhatkit.playonyt`.
     - **Messaging / Calling:** `"send message"`, `"phone call"`, or `"video call"` + contact name from `contacts` table -> prompts for `"whatsapp"` or `"mobile"` (ADB) mode.
     - **Location:** `"my location"`, `"where am i"`, `"what is my location"`, `"where are you"` -> fetches IP location from `https://ipinfo.io`.
     - **Date & Time:** Queries containing `"time"` or `"date"`.
     - **Greetings:** `"hello"`, `"hi"`, `"hii"`, `"hey"`.
     - **How-to Mode:** `"activate how to do mode"` -> searches WikiHow via `pywikihow` (or opens Google search) in a loop until `"exit"`, `"stop"`, or `"close"`.
     - **Gemini AI Fallback:** All other queries are sent to `gemini-2.0-flash` via `google-genai`, converted from Markdown to plain text, displayed in the chat UI, and spoken aloud.
4. **Shutdown:**
   - Closing the main Eel/Jarvis process (`p1`) automatically terminates the background hotword listener (`p2`) and prints `"system stop"`.

---

## Face Authentication Setup (Retraining / New User)

The repository already includes trained samples (`engine/auth/samples/face.1.1.jpg`–`face.1.100.jpg`) and `engine/auth/trainer/trainer.yml` for ID `1` (`Barsha` in `engine/auth/recoganize.py`).

To capture and train a new face:

1. **Capture samples** (requires webcam; captures up to 100 images or stops on `ESC`):
   ```powershell
   python engine\auth\sample.py
   ```
   Enter a numeric user ID (e.g., `1`) when prompted. If adding a new ID (e.g., `2`), also add the corresponding name at that index in `names` inside `engine/auth/recoganize.py`.
2. **Train the model:**
   ```powershell
   python engine\auth\trainer.py
   ```
   This regenerates `engine/auth/trainer/trainer.yml`.

---

## Managing Apps, Websites, Contacts & Profile (`jarvis.db`)

- **Via UI (Recommended):** Open the **Settings** modal inside the web interface to view, add, or delete:
  - **Personal Info** (`info` table)
  - **System Commands** (`sys_command` table — app name and `.exe` path)
  - **Web Commands** (`web_command` table — site name and URL)
  - **Contacts** (`contacts` table — name, phone number, email, city)
- **Note on `engine/db.py`:** `engine/db.py` is a scratch/setup script containing mostly commented-out SQL examples plus an active `INSERT INTO contacts` statement, so avoid running it unless you intend to insert that record.
