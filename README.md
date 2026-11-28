# J.A.R.V.I.S. — Dual-Mode AI Voice Assistant, Windows Desktop App & Touch Web HUD

**J.A.R.V.I.S.** is a zero-API-key, dual-mode personal AI assistant built with Python, Flask, local GPU-accelerated [Ollama](https://docs.ollama.com/windows), and an Apple-inspired **SF Pro** blue-and-white **Liquid Glass Web HUD** featuring a cursor-reactive fluid aurora background, live morphing **Dynamic Island**, `Ctrl+K` / `⌘K` **Spotlight Command Palette**, voice-reactive 3D Arc-Reactor core, and **In-Browser Whisper AI** speech recognition.

It runs in **two complete modes** from the exact same codebase:

1. **Way 1 — Cloud Web Mode (Vercel + Supabase):** Open in any browser anywhere in the world with **zero installation** and **zero API keys required**. Includes live streaming keyless cloud AI, continuous hands-free wake-word sessions, automatic on-device Whisper voice transcription (with auto-stop silence detection) for Brave/Firefox/Safari, visitor local timezone clock, Celsius (`°C`) weather for the visitor's city, Personas, Focus Timers, and cloud-synced Quick Notes & Chat History in Supabase.
2. **Way 2 — Local Windows Desktop Mode (One-Click Desktop Icon + Ollama):** Full Windows OS & hardware control—local **~1 GB RAM** GPU-accelerated [Ollama](https://ollama.com/library/llama3.2) (`llama3.2:1b` on Intel Arc/NVIDIA/AMD), custom **Windows Desktop Icon** (`J.A.R.V.I.S`) with silent Python 3.12 launching, hands-free Spotify desktop launch + maximize + #1 track auto-play, live CPU/RAM/Battery gauges, Windows volume & brightness sliders, one-tap **Free RAM** model unload, clipboard summarization, screenshots, lock screen, and app launching.

> **Browser Recommendation for Web Mode:** When using J.A.R.V.I.S. through the web (either on Vercel or locally via `server.py`), **Google Chrome works best**. Chrome provides instant native Web Speech API recognition, continuous hands-free `"Jarvis"` wake-word detection, smooth fluid animations, and reliable Web Speech synthesis. Microsoft Edge also works great. On **Brave, Firefox, and Safari** (where Google's Web Speech servers are blocked or unavailable), Jarvis automatically switches to **100% local In-Browser Whisper AI** (`Xenova/whisper-tiny.en` via [Transformers.js](https://www.jsdelivr.com/package/npm/@huggingface/transformers)) with **automatic silence detection**—no API keys and no `401`/`403` errors.

- **Live Web App:** [jarvis-sepia-omega-42.vercel.app](https://www.google.com/search?q=https%3A%2F%2Fwww.google.com%2Furl%3Fsa%3DE%26source%3Dgmail%26q%3Dhttps%3A%2F%2Fjarvis-sepia-omega-42.vercel.app)
- **GitHub Repository:** [lowkeycrackhead/jarvis](https://www.google.com/search?q=https://github.com/lowkeycrackhead/jarvis)

---

## Complete Feature Matrix: Cloud Mode vs. Local Windows Mode

| Capability | Way 1: Cloud Web Mode (Vercel + Supabase) | Way 2: Local Windows Mode (Desktop Icon / `start.bat`) |
| :--- | :--- | :--- |
| **Installation Required** | None — open the URL in a browser (**Google Chrome recommended**) | One-click `start.bat` + `create_desktop_icon.bat` on Windows 10/11 |
| **API Keys Required** | **None** (100% keyless Cloud AI; Supabase optional for cloud persistence) | **None** (runs locally on Ollama + keyless Cloud AI fallback) |
| **Apple SF Pro Fluid Liquid Glass HUD** | Yes — cursor-reactive blue/aqua/sapphire/white aurora, iridescent light trail, specular hover shimmer, Dynamic Island, `⌘K` Spotlight | Yes |
| **Voice Input (Chrome / Edge)** | Native Web Speech API with continuous `"Jarvis"` wake-word mode | Native Web Speech API + optional host PC microphone (`Mic: computer`) |
| **Voice Input (Brave / Firefox / Safari)** | Automatic **In-Browser Whisper AI** (`Xenova/whisper-tiny.en`, ~40 MB cached once) + **1.25s auto-stop silence detection (VAD)** | Same + optional `Mic: computer` toggle |
| **Continuous Active Session** | Say `"Jarvis"` once to activate; stays active until `"stop"`, `"quit"`, `"exit"`, `"shutdown"`, `"thank you"`, or `"thanks"` | Same across both Web HUD (`server.py`) and voice-only terminal (`main.py`) |
| **Auto-Pause Mic for Music** | Automatically pauses mic listening right after `"play ..."` or `"open spotify"` so Bluetooth/Windows restores full stereo music volume | Same |
| **AI Engine & Streaming** | Keyless Cloud AI (Pollinations + Wikipedia) with live SSE streaming | Local Ollama (`llama3.2:1b`, ~1 GB RAM, 60s auto-unload, `num_ctx=768`) + automatic keyless Cloud AI fallback |
| **Personas & Memory** | **Butler**, **Coder**, **Study Tutor** + Supabase cloud chat history | **Butler**, **Coder**, **Study Tutor** + capped 10-turn local memory / Supabase history |
| **Time, Date & Weather** | Auto-detects each visitor's browser timezone (`Intl.DateTimeFormat` + UTC offset) & visitor's city Celsius (`°C`) weather (`x-vercel-ip-city`) | Local Windows timezone & Celsius (`°C`) weather for your city or any named city |
| **Quick Notes & Focus Timers** | Persisted in Supabase PostgreSQL (`jarvis_notes`, `jarvis_timers`) | Persisted in `jarvis_data.json` (or Supabase if configured) |
| **Spotify Control** | Launches your installed Spotify desktop app via `spotify:` / `spotify:search:` URI | Launches & maximizes Spotify desktop app via Win32 API, verifies foreground focus, searches, and **auto-plays** the #1 track |
| **Music & Web Shortcuts** | Popup-safe instant opening for YouTube, Instagram, Facebook, GitHub, Gmail, WhatsApp, X, Reddit, LinkedIn, Netflix, Amazon + **Open Link ↗** fallback button | Same + custom YouTube shortcuts in `musiclibrary.py` & Windows media keys (`playpause` / `space`) |
| **Windows PC Controls & Gauges** | Hidden automatically in Cloud Mode (browsers block OS hardware access) | Live CPU/RAM/Battery gauges, Windows volume & brightness sliders, one-tap **Free RAM**, lock screen, desktop screenshot, clipboard read/summarize, open/close apps |
| **Live Task Cancellation** | **Stop Task** button, **Dynamic Island** tap, swipe-left on active task bar, or `Esc` | Same + cooperative Python thread cancellation (`_cancel_event`) |
| **Windows Desktop App Icon** | Pin/install tab as Chrome app | Native **`J.A.R.V.I.S`** Windows Desktop icon (`jarvis.ico`) with silent Python 3.12 launcher |

---

## Way 1: Cloud Web Mode (Zero Install — Vercel + Supabase)

### How to Use the Live Website

1. Open **[jarvis-sepia-omega-42.vercel.app](https://www.google.com/search?q=https%3A%2F%2Fwww.google.com%2Furl%3Fsa%3DE%26source%3Dgmail%26q%3Dhttps%3A%2F%2Fjarvis-sepia-omega-42.vercel.app)** — **Google Chrome works best** for instant hands-free voice control.
2. **Start Talking:**
   - **On Chrome / Edge:** Tap the glowing blue-and-white glass orb once, then say **"Jarvis"**. Jarvis switches to continuous active mode and answers follow-up questions without repeating the wake word until you say **"stop"**, **"quit"**, **"exit"**, **"shutdown"**, **"thank you"**, or **"thanks"**.
   - **On Brave / Firefox / Safari:** Tap the orb once and speak naturally. On first use, Jarvis downloads the compact **Whisper AI** model (~40 MB, cached permanently in your browser). Automatic silence detection stops recording **1.25 seconds after you finish speaking**, transcribes locally inside your browser, and sends the command—no second tap needed.
   - **Hold-to-Talk:** Press and hold the glowing orb (or mic button) for 0.4s—or press `Space`—to arm instant listening immediately.
3. **Move Your Cursor / Finger:** Sweep across the HUD to swirl the live blue-and-white fluid aurora mesh, trigger iridescent cursor trails, and shift glass card highlights in real time.
4. **Quick Command Spotlight:** Press **`Ctrl+K` / `⌘K`** (or tap the **Dynamic Island** pill at the top) to search and launch any command in two keystrokes.
5. **HUD Control Panel:** Click **HUD Panel** in the top bar to switch Personas (**Butler**, **Coder**, **Study Tutor**), start Focus Timers (`+5m`, `+15m`, `+25m`), or add/delete cloud-synced Quick Notes.
6. **Cancel Anything:** Tap **Stop Task**, tap the expanded **Dynamic Island**, swipe left on the active task bar, or press **`Esc`**.

### Cloud Deployment Requirements (Deploy Your Own Copy)

- **Hosting:** Free [Vercel](https://vercel.com/docs/frameworks/backend/flask) account linked to GitHub (auto-detects Flask via `server.py` and `vercel.json`).
- **Database (Optional, Recommended):** Free Supabase project (can be created in one click inside Vercel's **Storage** tab).
- **Cloud Python Packages** (installed automatically by Vercel from `requirements.txt` — Windows desktop packages are skipped automatically on Linux via `; sys_platform == "win32"` markers):
  - `flask`
  - `python-dotenv`
- **API Keys Needed:** **Zero** (no Gemini or OpenAI API key required).

### Step-by-Step Vercel + Supabase Deployment

1. **Fork or Push to GitHub:** Push this repository to your GitHub account.
2. **Import into Vercel:**
   - Go to Vercel → **Add New → Project** → import your `jarvis` repository.
   - Vercel automatically detects **Flask** (`server.py` + `vercel.json`) and deploys in ~15–20 seconds.
3. **Make Your Deployment Public (Optional):**
   - Always share your **Production domain** (e.g., `https://jarvis-sepia-omega-42.vercel.app`), not per-commit preview URLs.
   - If you also want preview URLs public without login prompts, go to Vercel → **Settings → Deployment Protection** → disable **Vercel Authentication** → **Save**.
4. **Link Supabase for Cloud Notes, Timers & Chat History:**
   - Inside your Vercel project, open **Storage → Create Database → Supabase (Free Plan)** and confirm. Vercel automatically injects `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
   - Click **Open in Supabase** → open **SQL Editor → New query** → paste the entire contents of `supabase_schema.sql` → click **Run**.
   - This creates three tables with Row Level Security policies: `jarvis_notes`, `jarvis_timers`, and `jarvis_messages`.
   - Redeploy once (or push any commit). The top-left HUD badge switches to **`CLOUD · SUPABASE`**.

---

## Way 2: Local Windows Desktop Mode (Full Hardware, Ollama & Desktop Icon)

### System & Software Requirements

- **Operating System:** Windows 10 (22H2+) or Windows 11 (64-bit)
- **Python:** **Python 3.12** strongly recommended (Python 3.10–3.12 have prebuilt Windows wheels for `PyAudio`; if you also have Python 3.14 installed, `launch_jarvis.ps1` automatically prioritizes `py -3.12`)
- **Browser:** **Google Chrome** recommended (launched automatically by the desktop icon to `http://127.0.0.1:5000`)
- **Hardware:**
  - Microphone (built-in laptop mic or headset)
  - 8–16 GB RAM (configured for **~1 GB RAM** local AI usage via `llama3.2:1b` + 60s auto-unload + `num_ctx=768`)
  - Optional GPU: Intel Arc, NVIDIA, or AMD GPU for fast local inference
- **Optional Software:**
  - [Ollama for Windows](https://ollama.com/download/windows) (installed automatically by `start.bat`)
  - Spotify Desktop App (standard or Microsoft Store) for hands-free Spotify playback
- **Python Dependencies** (unified inside `requirements.txt` — automatically installs all 10 packages on Windows):
  - Web & Config: `flask`, `python-dotenv`
  - Voice & Audio: `SpeechRecognition`, `PyAudio`, `gTTS`, `pygame`
  - Desktop Control & Telemetry: `pywhatkit`, `pyautogui`, `psutil`, `Pillow`

### Option A: One-Click Auto-Setup (`start.bat`) — Recommended

Clone the repository and double-click **`start.bat`** (or run it in PowerShell):

```powershell
git clone https://github.com/lowkeycrackhead/jarvis.git
cd jarvis
.\start.bat
```

On first run, `start.bat` + `setup.ps1` automatically:
1. Creates a `.venv` virtual environment and installs all Windows packages from `requirements.txt`.
2. Copies `.env.example` to `.env` if missing.
3. Detects Intel Arc / Intel GPUs (without NVIDIA) and enables Vulkan GPU acceleration (`OLLAMA_VULKAN=1`, `OLLAMA_IGPU_ENABLE=1`).
4. Installs [Ollama for Windows](https://ollama.com/download/windows) if missing and pulls **`llama3.2:1b`** (~1.3 GB download, ~1 GB RAM).
5. Starts `server.py` and opens the HUD at `http://127.0.0.1:5000`.

To run hands-free **voice-only terminal mode** (`main.py`, no browser) instead:

```powershell
.\start.bat -VoiceOnly
```

### Creating the One-Tap Windows Desktop Icon

Once your files are extracted in your project folder, double-click **`create_desktop_icon.bat`** once:

- Places a custom **`J.A.R.V.I.S`** shortcut (with the metallic blue-and-white holographic Arc Core `jarvis.ico` logo) directly onto your Windows Desktop (supports both standard and OneDrive Desktop paths).
- Double-clicking **`J.A.R.V.I.S`** on your Desktop runs `launch_jarvis.vbs` → `launch_jarvis.ps1`, which:
  1. Checks if `http://127.0.0.1:5000/api/health` is already running—if yes, immediately opens Chrome to Jarvis.
  2. Otherwise finds **Python 3.12** (`py -3.12`, standard `Python312` paths, or `.venv`) with `flask` installed and starts `server.py` silently in the background (no black console window, safe for folder paths containing spaces like `C:\coding projects\...`).
  3. Waits until Flask responds `200 OK` on port `5000`, then opens **Google Chrome** directly to `http://127.0.0.1:5000`.
  4. Writes startup logs to `jarvis_launch.log` and `jarvis_launch_err.log` if anything ever needs debugging.

### Option B: Manual Local Setup (PowerShell)

```powershell
# 1. Install all Windows dependencies (using Python 3.12)
py -3.12 -m pip install -r requirements.txt

# 2. Copy .env.example to .env
copy .env.example .env

# 3. Install Ollama for Windows and pull the low-RAM 1B model
irm https://ollama.com/install.ps1 | iex
$env:Path += ";$env:LOCALAPPDATA\Programs\Ollama"
ollama pull llama3.2:1b

# 4. Run the Web HUD (or py -3.12 main.py for voice-only mode)
py -3.12 server.py
```

If PowerShell blocks `irm`, install Ollama via WinGet ([winstall](https://winstall.app/apps/Ollama.Ollama)): `winget install --id Ollama.Ollama`.

### Intel Arc GPU Acceleration & ~1 GB Low-RAM Tuning

On Windows laptops with **Intel Arc integrated graphics**, Ollama defaults to 100% CPU unless Vulkan + iGPU detection are enabled ([Intel Arc Windows guide](https://dev.to/fanmixco/how-to-enable-ollama-gpu-acceleration-on-intel-arc-in-windows-2ll6)):

```powershell
setx OLLAMA_VULKAN 1
setx OLLAMA_IGPU_ENABLE 1
```

Then quit Ollama from the Windows system tray, reopen it, run `ollama run llama3.2:1b "hi"`, and verify with `ollama ps` that the **PROCESSOR** column shows **`100% GPU`** ([Popular AI guide](https://www.popularai.org/p/fix-ollama-cpu-offloading-slow-inference)). (`setup.ps1` applies this automatically on Intel GPU laptops.)

**Built-in Low-RAM Optimizations:**
- Uses **`llama3.2:1b`** by default (~1 GB RAM while active) with `OLLAMA_NUM_CTX=768`.
- Automatically unloads the model after **60 seconds idle** (`OLLAMA_KEEP_ALIVE=60s`), dropping Ollama RAM back to ~0 MB.
- One-tap **Free RAM** button inside **HUD Panel** (`POST /api/system/unload`) immediately unloads Ollama (`keep_alive: 0`) and runs Python garbage collection.
- `pygame.mixer` is lazy-loaded only when `main.py` speaks locally (zero audio buffer allocated in Web HUD mode).
- Chrome pauses the 60 FPS fluid aurora canvas whenever the browser tab is hidden or minimized.

---

## Complete Voice & HUD Command Reference

| Category | Example Voice / Typed Commands | Local Windows Mode | Cloud Vercel Mode |
| :--- | :--- | :--- | :--- |
| **Wake & Deactivate** | `"Jarvis"` → stays active across all commands → `"stop"`, `"quit"`, `"exit"`, `"shutdown"`, `"shut down"`, `"thank you"`, `"thanks"`, `"thank you jarvis"`, `"thanks jarvis"` | Full support (Web HUD & terminal) | Full support (best on Chrome) |
| **AI Routing** | `"use ollama"`, `"use cloud"`, `"use auto"` | Switches between local Ollama (`llama3.2:1b`), keyless Cloud AI, or Auto | Keyless Cloud AI |
| **Personas & Memory** | `"coder mode"`, `"tutor mode"`, `"butler mode"`, `"clear memory"`, `"reset memory"` | Full support | Full support |
| **Spotify** | `"open spotify"`, `"play blinding lights on spotify"`, `"pause spotify"`, `"stop spotify"` | Launches & maximizes Spotify via Win32, verifies focus, searches & **auto-plays #1 track**; auto-pauses mic | Opens Spotify desktop app via `spotify:` / `spotify:search:` URI; auto-pauses mic |
| **Music & YouTube** | `"play lip shade"` *(from `musiclibrary.py`)*, `"play [song name]"`, `"stop music"`, `"pause music"` | Plays from `musiclibrary.py` or YouTube + media keys; auto-pauses mic | Opens YouTube search tab; auto-pauses mic |
| **Websites** | `"open youtube"`, `"open yt"`, `"open instagram"`, `"open insta"`, `"open facebook"`, `"open fb"`, `"open github"`, `"open gmail"`, `"open whatsapp"`, `"open google"`, `"open reddit"`, `"open twitter"`, `"open x"`, `"open linkedin"`, `"open netflix"`, `"open amazon"` | Opens in default browser | Popup-safe instant tab open + **Open Link ↗** chip |
| **Time, Date & Weather** | `"what time is it"`, `"what is today's date"`, `"what is the time and date"`, `"how is the weather today"`, `"weather in Amritsar"` | Local Windows clock + Celsius (`°C`) weather | Visitor browser timezone + visitor city Celsius (`°C`) weather |
| **Windows PC Controls** | `"system status"`, `"battery"`, `"cpu usage"`, `"ram usage"`, `"set volume to 60"`, `"volume up"`, `"volume down"`, `"mute"`, `"set brightness to 80"`, `"take a screenshot"`, `"lock screen"`, `"open vs code"`, `"open chrome"`, `"open calculator"`, `"open notepad"`, `"open task manager"`, `"open terminal"`, `"open settings"`, `"close chrome"`, `"close spotify"` | Full native Windows control + live sliders & gauges in HUD Panel | Not available (browser security limit) |
| **Clipboard** | `"read my clipboard"`, `"summarize my clipboard"`, `"explain what i copied"` | Reads Windows clipboard & summarizes via AI | Not available |
| **Timers & Quick Notes** | `"set a 25 minute timer for focus"`, `"set a 5 minute timer"`, `"note down revise maths"`, `"read my notes"` | Saved in `jarvis_data.json` (or Supabase) + live countdown & chime in HUD Panel | Synced in Supabase + live countdown & chime |
| **General AI Q&A** | Any question, coding help, study concept, or follow-up | Local Ollama (`llama3.2:1b`) → keyless Cloud AI fallback | Keyless Cloud AI |
| **Cancel Active Task** | Click **Stop Task**, tap **Dynamic Island**, swipe left on task bar, or press `Esc` | Cancels AI stream, speech & waits immediately | Cancels AI stream & speech immediately |

---

## Complete Project File Structure

| File | Purpose |
| :--- | :--- |
| `main.py` | Core voice assistant: persistent wake-word loop, Ollama streaming & low-RAM config (`llama3.2:1b`, `num_ctx=768`, `60s` unload), keyless Cloud AI fallback (Pollinations + Wikipedia), Celsius weather, timezone-aware clock, Win32 64-bit Spotify focus & auto-play, and command router |
| `server.py` | Flask backend serving `index.html`, SSE live token streaming (`/api/stream`), Supabase history/notes/timers, timezone & visitor city headers, AI/persona switching, and Windows PC telemetry & controls |
| `jarvis_extras.py` | Modular helper for Personas (`butler`, `coder`, `tutor`), zero-dependency Supabase REST client, local JSON persistence (`jarvis_data.json`), `psutil`/PowerShell PC telemetry, Windows CoreAudio volume & WMI brightness, lock screen, app launcher/closer, clipboard, and desktop screenshots |
| `index.html` | Self-contained Apple SF Pro blue-and-white Liquid Glass Web HUD: cursor-reactive fluid aurora canvas, iridescent light trail, Dynamic Island, `⌘K` Spotlight command palette, real Web Audio mic-reactive orb, In-Browser Whisper AI + auto-stop VAD (for Brave/Firefox/Safari), auto-pause mic on music, and slide-over HUD Control Panel |
| `musiclibrary.py` | Custom dictionary mapping favorite song names to direct YouTube URLs |
| `jarvis.ico` | Multi-resolution (`16×16` to `256×256`) transparent-edge metallic blue-and-white Arc Core Windows desktop icon |
| `create_desktop_icon.bat` & `create_desktop_icon.ps1` | One-click installer that creates the **`J.A.R.V.I.S`** shortcut on your Windows Desktop |
| `launch_jarvis.vbs` & `launch_jarvis.ps1` | Silent Windows desktop launcher that finds Python 3.12 with Flask, starts `server.py` in the background (space-in-path safe), waits until port `5000` is ready, and opens Chrome |
| `start.bat` & `setup.ps1` | One-click full Windows bootstrapper (`.venv`, dependencies, Intel Arc Vulkan GPU setup, Ollama install, `llama3.2:1b` pull, and launch) |
| `vercel.json` | Vercel Flask serverless configuration bundling `index.html`, `jarvis_extras.py`, and `musiclibrary.py` |
| `supabase_schema.sql` | PostgreSQL schema + RLS policies for `jarvis_notes`, `jarvis_timers`, and `jarvis_messages` |
| `requirements.txt` | Unified dependency list (`flask`, `python-dotenv` everywhere; desktop packages auto-installed on Windows via `; sys_platform == "win32"`) |
| `.env.example` | Environment variable template (Ollama model, RAM tuning, and optional Supabase credentials) |
| `.vscode/settings.json` | VS Code workspace settings keeping Pylance diagnostics clean |
| `client.py` | Minimal test script calling `main.aiprocess(...)` directly |
| `dockerfile` | Optional container definition |

---

## Environment Variables

| Variable | Default | Where Used | Description |
| :--- | :--- | :--- | :--- |
| `AI_PROVIDER` | `auto` (local) / `cloud` (Vercel) | Local & Cloud | `auto` (prefers local Ollama, falls back to keyless Cloud AI), `ollama` (local only), or `cloud` (keyless Cloud AI only) |
| `OLLAMA_MODEL` | `llama3.2:1b` | Local | Local Ollama model name (`llama3.2:1b` for ~1 GB RAM, or `llama3.2:3b` for higher quality) |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Local | Local Ollama HTTP endpoint |
| `OLLAMA_KEEP_ALIVE` | `60s` | Local | How long Ollama stays loaded in RAM after a reply before auto-unloading |
| `OLLAMA_NUM_CTX` | `768` | Local | Context window size for Ollama (lower = much less RAM) |
| `OLLAMA_VULKAN` | `1` *(Windows env)* | Local (Intel Arc) | Enables Vulkan GPU offloading on Intel Arc laptops |
| `OLLAMA_IGPU_ENABLE` | `1` *(Windows env)* | Local (Intel Arc) | Enables integrated GPU detection in Ollama |
| `JARVIS_PERSONA` | `butler` | Local & Cloud | Startup persona (`butler`, `coder`, or `tutor`) |
| `SUPABASE_URL` / `NEXT_PUBLIC_SUPABASE_URL` | *(none)* | Cloud & Optional Local | Supabase project URL for cloud-synced notes, timers & chat history |
| `SUPABASE_KEY` / `NEXT_PUBLIC_SUPABASE_ANON_KEY` | *(none)* | Cloud & Optional Local | Supabase anon or service-role key |

---

## Complete REST & SSE API Reference (`server.py`)

| Method & Route | Purpose |
| :--- | :--- |
| `GET /` | Serves `index.html` (also aliased at `/index.html` and `/server.py`) |
| `GET /api/health` | Returns server status, busy flag, active task label, AI provider, detected Ollama model & readiness, active persona, `cloud` flag, and `supabase_ready` |
| `POST /api/stream` | Main HUD endpoint: streams AI replies word-by-word via Server-Sent Events (SSE) or executes direct commands (accepts `text`, `tz`, `tz_offset`; reads `x-vercel-ip-city`) |
| `POST /api/command` | Non-streaming JSON command execution |
| `POST /api/stop` | Immediately cancels any active AI stream, speech output, or automation wait |
| `POST /api/provider` | Switches AI routing mode (`auto`, `ollama`, `cloud`) |
| `POST /api/persona` | Switches active persona (`butler`, `coder`, `tutor`) |
| `POST /api/memory/clear` | Clears multi-turn conversation history |
| `POST /api/listen` | Records one spoken phrase from the host PC microphone (local Windows mode only) |
| `GET /api/history` | Fetches the latest 24 messages from Supabase (`jarvis_messages`) |
| `GET /api/system` | Returns live CPU %, RAM %, battery %, brightness, persona, notes, and timers (local Windows mode) |
| `POST /api/system/unload` | Unloads the active Ollama model (`keep_alive: 0`) and runs Python GC to immediately free RAM |
| `POST /api/system/volume` | Sets Windows master volume (`{"level": 0..100}`) or steps (`{"action": "up" \| "down" \| "mute"}`) |
| `POST /api/system/brightness` | Sets Windows screen brightness (`{"level": 0..100}`) via WMI |
| `POST /api/system/action` | Runs Windows actions: `screenshot`, `lock`, or `launch` (`{"action": "launch", "app": "vs code"}`) |
| `GET /api/notes`, `POST /api/notes`, `DELETE /api/notes/<id>` | List, create, and delete persistent Quick Notes (Supabase or local JSON) |
| `GET /api/timers`, `POST /api/timers`, `DELETE /api/timers/<id>` | List, start, and cancel Focus Timers (Supabase or local JSON) |

---

## Troubleshooting & Quick Fixes

- **Best browser for Web Mode:** Use **Google Chrome** for continuous hands-free `"Jarvis"` wake-word detection. On Brave/Firefox/Safari, Jarvis automatically uses local **In-Browser Whisper AI** with 1.25s auto-stop silence detection (first run caches ~40 MB once).
- **Music goes silent or muffled when opening Jarvis (Windows / Bluetooth):**
  1. Press `Win + R` → run `mmsys.cpl` → **Communications** tab → select **Do nothing** → **Apply**.
  2. For Bluetooth earbuds: in `mmsys.cpl` → **Recording** tab → set your **laptop's built-in microphone** as Default Device so Bluetooth stays in Stereo mode.
  3. Jarvis also automatically pauses its mic right after `"play ..."` or `"open spotify"`.
- **Ollama uses 100% CPU on Intel Arc:** Run `setx OLLAMA_VULKAN 1` and `setx OLLAMA_IGPU_ENABLE 1`, quit & reopen Ollama from the system tray, and verify `100% GPU` with `ollama ps`.
- **High RAM usage locally:** Make sure `.env` has `OLLAMA_MODEL=llama3.2:1b` (`ollama pull llama3.2:1b`), or click **Free RAM** inside **HUD Panel** anytime to unload the model immediately.
- **Desktop icon says Jarvis didn't respond on port 5000:** Open `jarvis_launch_err.log` in your project folder to see the exact Python message, and ensure Python 3.12 has `requirements.txt` installed (`py -3.12 -m pip install -r requirements.txt`).
- **Vercel asks friends to log in / sends approval email:** Share your public **Production URL** (`https://jarvis-sepia-omega-42.vercel.app`) instead of a per-commit preview URL, or turn off **Vercel Authentication** under Vercel → **Settings → Deployment Protection**.
- **VS Code shows hundreds of Pylance errors on `list`/`tuple`/`bool`:** Press `Ctrl+Shift+P` → **Python: Select Interpreter** → select your working Python 3.12 (or `.venv`) → **Developer: Reload Window**.
- **Spotify searches but doesn't auto-play on Vercel:** Browsers block hosted websites from sending keyboard shortcuts (`Ctrl+K` / `Shift+Enter`) to desktop apps. Use your local **`J.A.R.V.I.S`** desktop icon (`server.py`) for full hands-free Spotify maximize + auto-play.