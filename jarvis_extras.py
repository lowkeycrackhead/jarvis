# pyright: reportMissingImports=false, reportMissingModuleSource=false, reportOptionalMemberAccess=false, reportAttributeAccessIssue=false, reportGeneralTypeIssues=false
"""
jarvis_extras.py - Interactive Windows PC controls, live telemetry, Screen Vision,
Clipboard tools, Personas, and persistent Notes & Timers for J.A.R.V.I.S.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.request
import uuid
from typing import Any, Callable

try:
    import psutil  # type: ignore[import-not-found]
except Exception:
    psutil = None

try:
    from PIL import Image, ImageGrab  # type: ignore[import-not-found]
except Exception:
    Image = None
    ImageGrab = None

try:
    import pyautogui  # type: ignore[import-not-found]
except Exception:
    pyautogui = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "jarvis_data.json")
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")

_data_lock = threading.Lock()
_current_persona: str = os.getenv("JARVIS_PERSONA", "butler").strip().lower() or "butler"

PERSONAS: dict[str, dict[str, str]] = {
    "butler": {
        "name": "Butler",
        "prompt": (
            "You are Jarvis, a sharp, warm, and witty personal AI assistant. "
            "Respond in 1 to 3 concise spoken sentences with plain text only (no markdown, bullets, or asterisks). "
            "Address the user as Sir when natural."
        ),
    },
    "coder": {
        "name": "Coder",
        "prompt": (
            "You are Jarvis in Coding Buddy mode—a crisp, practical software engineer. "
            "Give direct, actionable answers for Python, web dev, debugging, and tools in 2 to 4 clear sentences. "
            "Avoid filler and keep explanations easy to follow."
        ),
    },
    "tutor": {
        "name": "Study Tutor",
        "prompt": (
            "You are Jarvis in Study Tutor mode—a clear, encouraging engineering and science tutor. "
            "Break concepts down step by step with simple real-world analogies in 2 to 4 plain sentences."
        ),
    },
}

if _current_persona not in PERSONAS:
    _current_persona = "butler"


def get_persona() -> str:
    return _current_persona


def set_persona(mode: str) -> str:
    global _current_persona
    clean = str(mode or "").strip().lower()
    aliases = {
        "jarvis": "butler",
        "default": "butler",
        "code": "coder",
        "coding": "coder",
        "dev": "coder",
        "study": "tutor",
        "teacher": "tutor",
    }
    clean = aliases.get(clean, clean)
    if clean in PERSONAS:
        _current_persona = clean
    return _current_persona


def get_system_instruction() -> str:
    return PERSONAS.get(_current_persona, PERSONAS["butler"])["prompt"]



# --- Supabase REST Persistence (auto-enabled when SUPABASE_URL & SUPABASE_KEY are set) ---
def _sb_creds() -> tuple[str, str]:
    url = (os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL") or "").strip().rstrip("/")
    key = (
        os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        or os.getenv("SUPABASE_KEY")
        or os.getenv("SUPABASE_ANON_KEY")
        or os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY")
        or ""
    ).strip()
    return url, key


def is_supabase_connected() -> bool:
    url, key = _sb_creds()
    return bool(url and key and "your-project" not in url and "your_supabase" not in key)


def _sb_request(method: str, path: str, payload: Any = None) -> Any:
    url, key = _sb_creds()
    if not (url and key):
        return None
    full_url = f"{url}/rest/v1/{path.lstrip('/')}"
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(full_url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read().decode("utf-8", errors="ignore").strip()
            return json.loads(raw) if raw else []
    except Exception as err:
        print(f"Supabase REST warning ({method} {path}): {err}")
        return None


def save_message(role: str, content: str, persona: str = "butler") -> None:
    if not is_supabase_connected() or not content:
        return
    _sb_request("POST", "jarvis_messages", {"role": role, "content": content[:4000], "persona": persona})


def list_messages(limit: int = 20) -> list[dict[str, Any]]:
    if not is_supabase_connected():
        return []
    rows = _sb_request("GET", f"jarvis_messages?select=role,content,persona,created_at&order=id.desc&limit={int(limit)}")
    if isinstance(rows, list):
        return list(reversed(rows))
    return []

# --- Persistent Notes & Timers (jarvis_data.json + Supabase) ---
def _load_data() -> dict[str, Any]:
    default_data: dict[str, Any] = {"notes": [], "timers": []}
    if not os.path.isfile(DATA_FILE):
        return default_data
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as fh:
            parsed = json.load(fh)
            if isinstance(parsed, dict):
                return {
                    "notes": list(parsed.get("notes") or []),
                    "timers": list(parsed.get("timers") or []),
                }
    except Exception:
        pass
    return default_data


def _save_data(data: dict[str, Any]) -> None:
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
    except Exception:
        pass


def list_notes() -> list[dict[str, Any]]:
    if is_supabase_connected():
        rows = _sb_request("GET", "jarvis_notes?select=id,text,created_at&order=created_at.desc&limit=50")
        if isinstance(rows, list):
            return rows
    with _data_lock:
        return list(_load_data()["notes"])


def add_note(text: str) -> dict[str, Any]:
    clean = str(text or "").strip()
    note = {
        "id": uuid.uuid4().hex[:8],
        "text": clean,
        "created_at": time.strftime("%I:%M %p · %b %d"),
    }
    if is_supabase_connected():
        _sb_request("POST", "jarvis_notes", {"id": note["id"], "text": clean})
        return note
    with _data_lock:
        data = _load_data()
        data["notes"].insert(0, note)
        data["notes"] = data["notes"][:50]
        _save_data(data)
    return note


def delete_note(note_id: str) -> bool:
    if is_supabase_connected():
        _sb_request("DELETE", f"jarvis_notes?id=eq.{urllib.request.quote(str(note_id))}")
        return True
    with _data_lock:
        data = _load_data()
        before = len(data["notes"])
        data["notes"] = [n for n in data["notes"] if n.get("id") != note_id]
        _save_data(data)
        return len(data["notes"]) < before


def list_timers() -> list[dict[str, Any]]:
    now = time.time()
    if is_supabase_connected():
        rows = _sb_request("GET", f"jarvis_timers?select=id,label,duration,started_at,ends_at&ends_at=gt.{now - 5}&order=ends_at.asc")
        if isinstance(rows, list):
            return rows
    with _data_lock:
        data = _load_data()
        active = [t for t in data["timers"] if float(t.get("ends_at", 0)) > now - 5]
        if len(active) != len(data["timers"]):
            data["timers"] = active
            _save_data(data)
        return active


def add_timer(label: str, seconds: int) -> dict[str, Any]:
    secs = max(5, min(86400, int(seconds)))
    now = time.time()
    timer = {
        "id": uuid.uuid4().hex[:8],
        "label": str(label or "Timer").strip() or "Timer",
        "duration": secs,
        "started_at": now,
        "ends_at": now + secs,
    }
    if is_supabase_connected():
        _sb_request("POST", "jarvis_timers", timer)
        return timer
    with _data_lock:
        data = _load_data()
        data["timers"].append(timer)
        _save_data(data)
    return timer


def cancel_timer(timer_id: str) -> bool:
    if is_supabase_connected():
        _sb_request("DELETE", f"jarvis_timers?id=eq.{urllib.request.quote(str(timer_id))}")
        return True
    with _data_lock:
        data = _load_data()
        before = len(data["timers"])
        data["timers"] = [t for t in data["timers"] if t.get("id") != timer_id]
        _save_data(data)
        return len(data["timers"]) < before


def parse_timer_seconds(text: str) -> tuple[int | None, str]:
    """Parse phrases like 'set a 5 minute timer for coffee' -> (300, 'coffee')."""
    low = text.lower()
    total = 0
    for val, unit in re.findall(r"(\d+)\s*(hours?|hrs?|hr|h|minutes?|mins?|min|m|seconds?|secs?|sec|s)\b", low):
        n = int(val)
        if unit.startswith("h"):
            total += n * 3600
        elif unit.startswith("m"):
            total += n * 60
        else:
            total += n
    if total <= 0:
        return None, "Timer"
    label_match = re.search(r"\b(?:for|called|named)\s+(.+)$", text, flags=re.IGNORECASE)
    label = label_match.group(1).strip() if label_match else "Focus Timer"
    # Avoid capturing the duration itself as the label
    if re.fullmatch(r"\d+\s*(?:hours?|hrs?|minutes?|mins?|seconds?|secs?)", label, flags=re.IGNORECASE):
        label = "Focus Timer"
    return total, label


# --- Live PC Telemetry & Windows Controls ---
def _run_ps(script: str, timeout: float = 3.5) -> str:
    if os.name != "nt":
        return ""
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", script],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return (res.stdout or "").strip()
    except Exception:
        return ""


def get_brightness() -> int | None:
    if os.name != "nt":
        return None
    out = _run_ps(
        "(Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightness -ErrorAction SilentlyContinue | Select-Object -First 1).CurrentBrightness",
        timeout=2.5,
    )
    try:
        return int(out)
    except Exception:
        return None


def set_brightness(level: int) -> bool:
    pct = max(0, min(100, int(level)))
    if os.name != "nt":
        return False
    _run_ps(
        f"$m = Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightnessMethods -ErrorAction SilentlyContinue | Select-Object -First 1; "
        f"if ($m) {{ Invoke-CimMethod -InputObject $m -MethodName WmiSetBrightness -Arguments @{{Timeout=1; Brightness={pct}}} | Out-Null }}",
        timeout=3.0,
    )
    return True


def set_volume(level: int) -> bool:
    """Set Windows master volume (0-100) cleanly via CoreAudio COM in PowerShell."""
    pct = max(0, min(100, int(level)))
    if os.name != "nt":
        return False
    ps = (
        "Add-Type -TypeDefinition @'\n"
        "using System.Runtime.InteropServices;\n"
        "[Guid(\"5CDF2C82-841E-4546-9722-0CF74078229A\"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]\n"
        "interface IAudioEndpointVolume {\n"
        "  int f(); int g(); int h(); int i();\n"
        "  int SetMasterVolumeLevelScalar(float fLevel, System.Guid pguidEventContext);\n"
        "  int j(); int GetMasterVolumeLevelScalar(out float pfLevel);\n"
        "}\n"
        "[Guid(\"D666063F-1587-4E43-81F1-B948E807363F\"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]\n"
        "interface IMMDevice { int Activate(ref System.Guid id, int clsCtx, int activationParams, out IAudioEndpointVolume aev); }\n"
        "[Guid(\"A95664D2-9614-4F35-A746-DE8DB63617E6\"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]\n"
        "interface IMMDeviceEnumerator { int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice endpoint); }\n"
        "[ComImport, Guid(\"BCDE0395-E52F-467C-8E3D-C4579291692E\")] class MMDeviceEnumeratorComObject {}\n"
        "public class AudioCtl {\n"
        "  public static void SetVol(float v) {\n"
        "    var en = (IMMDeviceEnumerator)(new MMDeviceEnumeratorComObject());\n"
        "    IMMDevice dev; en.GetDefaultAudioEndpoint(0, 1, out dev);\n"
        "    var iid = typeof(IAudioEndpointVolume).GUID;\n"
        "    IAudioEndpointVolume ep; dev.Activate(ref iid, 23, 0, out ep);\n"
        "    ep.SetMasterVolumeLevelScalar(v, System.Guid.Empty);\n"
        "  }\n"
        "}\n"
        "'@; "
        f"[AudioCtl]::SetVol({pct / 100.0:.2f})"
    )
    _run_ps(ps, timeout=4.0)
    return True


def adjust_volume(direction: str, steps: int = 5) -> None:
    if pyautogui is not None:
        key = "volumeup" if direction == "up" else "volumedown" if direction == "down" else "volumemute"
        count = 1 if key == "volumemute" else max(1, steps)
        for _ in range(count):
            try:
                pyautogui.press(key)
            except Exception:
                break


def get_system_stats() -> dict[str, Any]:
    stats: dict[str, Any] = {
        "cpu": None,
        "ram_pct": None,
        "ram_used_gb": None,
        "ram_total_gb": None,
        "battery_pct": None,
        "battery_plugged": None,
        "brightness": get_brightness(),
        "persona": _current_persona,
    }
    if psutil is not None:
        try:
            stats["cpu"] = round(psutil.cpu_percent(interval=0.1))
            vm = psutil.virtual_memory()
            stats["ram_pct"] = round(vm.percent)
            stats["ram_used_gb"] = round(vm.used / (1024 ** 3), 1)
            stats["ram_total_gb"] = round(vm.total / (1024 ** 3), 1)
            batt = psutil.sensors_battery()
            if batt is not None:
                stats["battery_pct"] = round(batt.percent)
                stats["battery_plugged"] = bool(batt.power_plugged)
        except Exception:
            pass
    elif os.name == "nt":
        # Lightweight PowerShell fallback if psutil isn't installed yet
        out = _run_ps(
            "$c = (Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average; "
            "$o = Get-CimInstance Win32_OperatingSystem; "
            "$tot = [math]::Round($o.TotalVisibleMemorySize / 1MB, 1); "
            "$used = [math]::Round(($o.TotalVisibleMemorySize - $o.FreePhysicalMemory) / 1MB, 1); "
            "$rp = [math]::Round(($used / $tot) * 100); "
            "$b = Get-CimInstance Win32_Battery | Select-Object -First 1; "
            "$bp = if ($b) { $b.EstimatedChargeRemaining } else { -1 }; "
            "Write-Output \"$c|$rp|$used|$tot|$bp\"",
            timeout=3.0,
        )
        parts = out.split("|")
        if len(parts) == 5:
            try:
                stats["cpu"] = round(float(parts[0]))
                stats["ram_pct"] = int(parts[1])
                stats["ram_used_gb"] = float(parts[2])
                stats["ram_total_gb"] = float(parts[3])
                if int(parts[4]) >= 0:
                    stats["battery_pct"] = int(parts[4])
            except Exception:
                pass
    return stats


def lock_screen() -> bool:
    if os.name != "nt":
        return False
    try:
        subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
        return True
    except Exception:
        return False


def launch_app(app_name: str) -> str | None:
    low = app_name.lower().strip()
    apps: dict[str, tuple[str, list[str]]] = {
        "vs code": ("VS Code", ["cmd", "/c", "start", "", "code"]),
        "vscode": ("VS Code", ["cmd", "/c", "start", "", "code"]),
        "visual studio code": ("VS Code", ["cmd", "/c", "start", "", "code"]),
        "chrome": ("Google Chrome", ["cmd", "/c", "start", "", "chrome"]),
        "edge": ("Microsoft Edge", ["cmd", "/c", "start", "", "msedge"]),
        "notepad": ("Notepad", ["notepad.exe"]),
        "calculator": ("Calculator", ["calc.exe"]),
        "calc": ("Calculator", ["calc.exe"]),
        "explorer": ("File Explorer", ["explorer.exe"]),
        "file explorer": ("File Explorer", ["explorer.exe"]),
        "task manager": ("Task Manager", ["taskmgr.exe"]),
        "terminal": ("Windows Terminal", ["cmd", "/c", "start", "", "wt"]),
        "settings": ("Windows Settings", ["cmd", "/c", "start", "", "ms-settings:"]),
    }
    for key, (label, cmd) in apps.items():
        if key in low:
            if os.name == "nt":
                try:
                    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return label
                except Exception:
                    pass
    return None


def close_app(app_name: str) -> str | None:
    low = app_name.lower().strip()
    procs: dict[str, tuple[str, str]] = {
        "chrome": ("Google Chrome", "chrome.exe"),
        "edge": ("Microsoft Edge", "msedge.exe"),
        "notepad": ("Notepad", "notepad.exe"),
        "spotify": ("Spotify", "Spotify.exe"),
        "vs code": ("VS Code", "Code.exe"),
        "vscode": ("VS Code", "Code.exe"),
        "calculator": ("Calculator", "CalculatorApp.exe"),
    }
    for key, (label, exe) in procs.items():
        if key in low and os.name == "nt":
            try:
                subprocess.run(["taskkill", "/IM", exe, "/F"], capture_output=True, timeout=4, check=False)
                return label
            except Exception:
                pass
    return None


# --- Clipboard ---
def get_clipboard_text() -> str:
    if os.name == "nt":
        txt = _run_ps("Get-Clipboard -Raw", timeout=2.5)
        if txt:
            return txt.strip()
    try:
        import tkinter as tk  # built-in
        root = tk.Tk()
        root.withdraw()
        txt = root.clipboard_get()
        root.destroy()
        return str(txt).strip()
    except Exception:
        return ""


# --- Screenshot & Screen Vision ---
VISION_MODEL_CANDIDATES: tuple[str, ...] = (
    "gemma3:4b",
    "gemma3:12b",
    "gemma3:27b",
    "gemma3:latest",
    "llama3.2-vision",
    "qwen2.5vl",
    "qwen3-vl",
    "llava",
    "minicpm-v",
    "moondream",
    "bakllava",
    "granite3.2-vision",
)


def decode_image_input(image_data: str | bytes | None, max_bytes: int = 8 * 1024 * 1024) -> tuple[bytes | None, str]:
    """Decode a base64 / data-URL or raw image bytes and normalize size for vision APIs."""
    if not image_data:
        return None, "image/jpeg"
    mime_type = "image/jpeg"
    raw_bytes: bytes | None = None
    if isinstance(image_data, (bytes, bytearray)):
        raw_bytes = bytes(image_data)
    else:
        txt = str(image_data).strip()
        m = re.match(r"^data:(image/[a-zA-Z0-9.+-]+);base64,(.+)$", txt, flags=re.IGNORECASE | re.DOTALL)
        if m:
            mime_type = m.group(1).lower()
            txt = m.group(2).strip()
        try:
            raw_bytes = base64.b64decode(txt, validate=False)
        except Exception:
            return None, mime_type
    if not raw_bytes or len(raw_bytes) > max_bytes:
        return None, mime_type

    if raw_bytes.startswith(b"\x89PNG"):
        mime_type = "image/png"
    elif raw_bytes.startswith(b"\xff\xd8"):
        mime_type = "image/jpeg"
    elif raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WEBP":
        mime_type = "image/webp"

    if Image is not None:
        try:
            with Image.open(io.BytesIO(raw_bytes)) as img:
                img.thumbnail((1280, 1280))
                buf = io.BytesIO()
                img.convert("RGB").save(buf, format="JPEG", quality=82)
                return buf.getvalue(), "image/jpeg"
        except Exception:
            pass
    return raw_bytes, mime_type


def capture_screenshot(save: bool = True) -> tuple[str | None, bytes | None]:
    """Capture desktop screenshot; returns (saved_path, jpeg_bytes)."""
    saved_path = None
    jpeg_bytes = None
    try:
        if ImageGrab is not None:
            img = ImageGrab.grab()
            if save:
                os.makedirs(SCREENSHOT_DIR, exist_ok=True)
                saved_path = os.path.join(SCREENSHOT_DIR, f"jarvis_{time.strftime('%Y%m%d_%H%M%S')}.png")
                img.save(saved_path)
            img.thumbnail((1280, 1280))
            buf = io.BytesIO()
            img.convert("RGB").save(buf, format="JPEG", quality=82)
            jpeg_bytes = buf.getvalue()
            return saved_path, jpeg_bytes
    except Exception:
        pass
    return saved_path, jpeg_bytes


def probe_ollama_vision_model(ollama_url: str = "http://127.0.0.1:11434") -> str | None:
    """Return an installed Ollama multimodal vision model name, or None."""
    try:
        req = urllib.request.Request(f"{ollama_url.rstrip('/')}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=1.2) as resp:
            tags = json.loads(resp.read().decode("utf-8", errors="ignore"))
        installed = [str(m.get("name", "")).strip() for m in (tags.get("models") or []) if m.get("name")]
        for cand in VISION_MODEL_CANDIDATES:
            for name in installed:
                nl = name.lower()
                if nl == cand or (cand == "gemma3:latest" and nl == "gemma3") or nl.startswith(cand + ":") or nl.startswith(cand + "-"):
                    return name
    except Exception:
        pass
    return None


def _resolve_gemini_key(explicit_key: str = "") -> str:
    key = (explicit_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    if not key or "put_your_" in key.lower():
        return ""
    return key


def _gemini_vision(
    image_bytes: bytes,
    mime_type: str,
    prompt: str,
    gemini_key: str = "",
    genai_module: Any = None,
    types_module: Any = None,
) -> str | None:
    """Analyze an image using Gemini 2.5 Flash via SDK or direct REST fallback."""
    key = _resolve_gemini_key(gemini_key)
    if not key:
        return None
    full_prompt = f"{get_system_instruction()}\n\nUser asks about their screen/image: {prompt}"

    if genai_module is None or types_module is None:
        try:
            from google import genai as _genai  # type: ignore[import-not-found]
            from google.genai import types as _types  # type: ignore[import-not-found]
            genai_module, types_module = _genai, _types
        except Exception:
            genai_module, types_module = None, None

    if genai_module is not None and types_module is not None:
        try:
            client = genai_module.Client(api_key=key)
            part = types_module.Part.from_bytes(data=image_bytes, mime_type=mime_type)
            resp = client.models.generate_content(model="gemini-2.5-flash", contents=[part, full_prompt])
            txt = (getattr(resp, "text", None) or "").strip()
            if txt:
                return txt
        except Exception as err:
            print(f"Gemini vision SDK warning: {err}")

    try:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        payload = {
            "contents": [
                {
                    "parts": [
                        {"inline_data": {"mime_type": mime_type, "data": b64}},
                        {"text": full_prompt},
                    ]
                }
            ],
            "generationConfig": {"maxOutputTokens": 280, "temperature": 0.35},
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={urllib.request.quote(key)}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=16) as resp:
            parsed = json.loads(resp.read().decode("utf-8", errors="ignore"))
        cands = parsed.get("candidates") or []
        if cands:
            parts = ((cands[0].get("content") or {}).get("parts")) or []
            txt = "".join(str(p.get("text") or "") for p in parts).strip()
            if txt:
                return txt
    except Exception as err:
        print(f"Gemini vision REST warning: {err}")
    return None


def _ollama_vision(
    image_bytes: bytes,
    prompt: str,
    ollama_url: str = "http://127.0.0.1:11434",
    keep_alive: str = "60s",
) -> tuple[str | None, str | None]:
    """Analyze an image with a local Ollama vision model; returns (reply, model_name)."""
    vision_model = probe_ollama_vision_model(ollama_url)
    if not vision_model:
        return None, None
    try:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        payload = {
            "model": vision_model,
            "stream": False,
            "keep_alive": keep_alive,
            "messages": [
                {"role": "system", "content": get_system_instruction()},
                {"role": "user", "content": prompt, "images": [b64]},
            ],
            "options": {"num_predict": 220, "temperature": 0.35},
        }
        vreq = urllib.request.Request(
            f"{ollama_url.rstrip('/')}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(vreq, timeout=35) as vresp:
            parsed = json.loads(vresp.read().decode("utf-8", errors="ignore"))
            content = str((parsed.get("message") or {}).get("content") or "").strip()
            if content:
                return content, vision_model
    except Exception as err:
        print(f"Ollama vision warning ({vision_model}): {err}")
    return None, vision_model


def _pollinations_vision(image_bytes: bytes, mime_type: str, prompt: str) -> str | None:
    """Keyless cloud vision fallback via OpenAI-compatible multimodal endpoint."""
    try:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        payload = {
            "model": "openai",
            "messages": [
                {"role": "system", "content": get_system_instruction()},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}},
                    ],
                },
            ],
        }
        req = urllib.request.Request(
            "https://text.pollinations.ai/openai",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "JarvisVoiceAssistant/1.0"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=14) as resp:
            raw = resp.read().decode("utf-8", errors="ignore").strip()
            try:
                parsed = json.loads(raw)
                choices = parsed.get("choices") or []
                if choices:
                    content = str((choices[0].get("message") or {}).get("content") or "").strip()
                    if content:
                        return content
            except Exception:
                if raw and "<!DOCTYPE" not in raw and "<html" not in raw.lower():
                    return raw
    except Exception as err:
        print(f"Cloud vision warning: {err}")
    return None


def _windows_ocr_extract(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    """Extract visible text from an image using built-in Windows WinRT OCR (offline, zero deps)."""
    if os.name != "nt" or not image_bytes:
        return ""
    ext = ".png" if mime_type == "image/png" else ".jpg"
    fd, tmp_path = tempfile.mkstemp(prefix="jarvis_ocr_", suffix=ext)
    os.close(fd)
    ps = (
        "Add-Type -AssemblyName System.Runtime.WindowsRuntime\n"
        "$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]\n"
        "$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime]\n"
        "$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]\n"
        "function Await($WinRtTask, $ResultType) {\n"
        "  $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)\n"
        "  $netTask = $asTask.Invoke($null, @($WinRtTask))\n"
        "  $netTask.Wait(-1) | Out-Null\n"
        "  $netTask.Result\n"
        "}\n"
        "$fs = [System.IO.File]::OpenRead($env:JARVIS_OCR_PATH)\n"
        "try {\n"
        "  $stream = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($fs)\n"
        "  $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])\n"
        "  $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])\n"
        "  $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()\n"
        "  if ($engine) { $res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult]); Write-Output $res.Text }\n"
        "} finally {\n"
        "  $fs.Dispose()\n"
        "}"
    )
    env = os.environ.copy()
    env["JARVIS_OCR_PATH"] = tmp_path
    try:
        with open(tmp_path, "wb") as fh:
            fh.write(image_bytes)
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True,
            text=True,
            timeout=10.0,
            env=env,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            check=False,
        )
        return (res.stdout or "").strip()[:3500]
    except Exception:
        return ""
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except OSError:
            pass


def analyze_screen_detailed(
    question: str = "",
    *,
    image_data: str | bytes | None = None,
    provider: str = "auto",
    ollama_url: str = "http://127.0.0.1:11434",
    keep_alive: str = "60s",
    gemini_key: str = "",
    genai_module: Any = None,
    types_module: Any = None,
    text_ai_fn: Callable[[str], str] | None = None,
    save_capture: bool = False,
    cancel_check: Callable[[], bool] | None = None,
) -> dict[str, Any]:
    """Analyze a provided image or live desktop screenshot across local & cloud vision providers."""
    cancelled = cancel_check or (lambda: False)
    saved_path: str | None = None

    if image_data:
        img_bytes, mime_type = decode_image_input(image_data)
        if not img_bytes:
            return {
                "ok": False,
                "reply": "That image could not be read or exceeds 8 MB, Sir.",
                "engine": "none",
                "saved_path": None,
                "needs_capture": False,
            }
    elif os.name == "nt":
        saved_path, img_bytes = capture_screenshot(save=save_capture)
        mime_type = "image/jpeg"
        if not img_bytes:
            return {
                "ok": False,
                "reply": "I couldn't capture your screen, Sir. Make sure Pillow is installed (pip install Pillow).",
                "engine": "none",
                "saved_path": saved_path,
                "needs_capture": False,
            }
    else:
        return {
            "ok": False,
            "reply": "In Cloud mode, please choose Share Window or Tab (or paste an image) so I can see your screen, Sir.",
            "engine": "none",
            "saved_path": None,
            "needs_capture": True,
        }

    prompt = (question or "").strip() or "Briefly describe what is on my screen and help if there is an error or question."
    mode = (provider or "auto").strip().lower()

    if cancelled():
        return {"ok": False, "reply": "", "engine": "cancelled", "saved_path": saved_path, "needs_capture": False}

    # 1. Local Ollama multimodal vision (when in auto or ollama mode)
    if mode in {"auto", "ollama"}:
        ans, vmodel = _ollama_vision(img_bytes, prompt, ollama_url=ollama_url, keep_alive=keep_alive)
        if ans:
            return {"ok": True, "reply": ans, "engine": f"ollama:{vmodel}", "saved_path": saved_path, "needs_capture": False}

    if cancelled():
        return {"ok": False, "reply": "", "engine": "cancelled", "saved_path": saved_path, "needs_capture": False}

    # 2. Cloud multimodal vision (Gemini -> keyless Pollinations) when not locked to ollama-only
    if mode in {"auto", "cloud"}:
        g_ans = _gemini_vision(img_bytes, mime_type, prompt, gemini_key=gemini_key, genai_module=genai_module, types_module=types_module)
        if g_ans:
            return {"ok": True, "reply": g_ans, "engine": "gemini", "saved_path": saved_path, "needs_capture": False}
        if cancelled():
            return {"ok": False, "reply": "", "engine": "cancelled", "saved_path": saved_path, "needs_capture": False}
        p_ans = _pollinations_vision(img_bytes, mime_type, prompt)
        if p_ans:
            return {"ok": True, "reply": p_ans, "engine": "cloud", "saved_path": saved_path, "needs_capture": False}

    if cancelled():
        return {"ok": False, "reply": "", "engine": "cancelled", "saved_path": saved_path, "needs_capture": False}

    # 3. Offline Windows OCR + text LLM fallback (works even with text-only llama3.2:1b / 3b!)
    if os.name == "nt":
        ocr_text = _windows_ocr_extract(img_bytes, mime_type=mime_type)
        if ocr_text and not cancelled():
            if text_ai_fn is not None:
                ocr_prompt = (
                    f"The user asked about their screen: \"{prompt}\".\n"
                    f"Text read from the screen via OCR:\n{ocr_text}\n\n"
                    "Answer their question concisely based on this screen text."
                )
                txt_ans = (text_ai_fn(ocr_prompt) or "").strip()
                if txt_ans and not txt_ans.startswith("Ollama is not running") and txt_ans != "I am online and ready to assist you, Sir.":
                    return {"ok": True, "reply": txt_ans, "engine": "windows-ocr", "saved_path": saved_path, "needs_capture": False}
            preview = re.sub(r"\s+", " ", ocr_text).strip()[:480]
            return {"ok": True, "reply": f"I read this text on your screen, Sir: {preview}", "engine": "windows-ocr", "saved_path": saved_path, "needs_capture": False}

    hint = (
        "Run 'ollama pull gemma3:4b' for offline visual inspection."
        if mode == "ollama"
        else "Run 'ollama pull gemma3:4b' or set GEMINI_API_KEY in .env for full multimodal vision."
    )
    return {
        "ok": False,
        "reply": f"Screen captured, Sir, but no vision engine could analyze it right now. {hint}",
        "engine": "none",
        "saved_path": saved_path,
        "needs_capture": False,
    }


def analyze_screen(
    question: str,
    ollama_url: str = "http://127.0.0.1:11434",
    gemini_key: str = "",
    genai_module: Any = None,
    types_module: Any = None,
) -> str:
    """Capture screen and ask Gemini, Ollama vision, keyless cloud vision, or OCR to explain it."""
    res = analyze_screen_detailed(
        question,
        ollama_url=ollama_url,
        gemini_key=gemini_key,
        genai_module=genai_module,
        types_module=types_module,
    )
    return str(res.get("reply") or "")


# --- Spotify Live "Now Playing" Reader & Media Controls (Windows, zero API keys) ---
def get_spotify_now_playing() -> dict[str, Any]:
    """Read the currently playing track from Spotify's Windows title bar ('Artist - Song')."""
    result: dict[str, Any] = {"running": False, "playing": False, "track": "", "artist": "", "title": ""}
    if os.name != "nt":
        return result
    try:
        import ctypes
        from ctypes import wintypes

        pids: set[int] = set()
        if psutil is not None:
            for proc in psutil.process_iter(["pid", "name"]):
                if (proc.info.get("name") or "").lower() == "spotify.exe":
                    pids.add(int(proc.info["pid"]))
        if not pids:
            return result
        result["running"] = True

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsWindowVisible.restype = wintypes.BOOL
        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.restype = ctypes.c_int
        user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetWindowTextW.restype = ctypes.c_int
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD

        titles: list[str] = []

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def _cb(hwnd, _lp):
            pid = wintypes.DWORD(0)
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value in pids:
                n = user32.GetWindowTextLengthW(hwnd)
                if n > 0:
                    buf = ctypes.create_unicode_buffer(n + 1)
                    user32.GetWindowTextW(hwnd, buf, n + 1)
                    t = buf.value.strip()
                    if t and t.lower() not in {"default ime", "msctfime ui", "anglehiddenwindow"}:
                        titles.append(t)
            return True

        user32.EnumWindows(_cb, 0)
        for t in titles:
            if " - " in t:
                artist, track = t.split(" - ", 1)
                result["playing"] = True
                result["artist"] = artist.strip()
                result["track"] = track.strip()
                result["title"] = t
                return result
        if titles:
            result["title"] = titles[0]
    except Exception:
        pass
    return result


def control_media(action: str) -> bool:
    """Trigger Windows media keys: playpause, nexttrack, prevtrack."""
    act = str(action or "").strip().lower()
    mapping = {
        "playpause": "playpause",
        "toggle": "playpause",
        "pause": "playpause",
        "play": "playpause",
        "next": "nexttrack",
        "nexttrack": "nexttrack",
        "prev": "prevtrack",
        "previous": "prevtrack",
        "prevtrack": "prevtrack",
    }
    key = mapping.get(act)
    if not key or pyautogui is None:
        return False
    try:
        pyautogui.press(key)
        return True
    except Exception:
        return False


# --- Native Windows Global Hotkey (Alt+Space or Ctrl+Alt+J) ---
_hotkey_counter: int = 0
_hotkey_label: str = ""
_hotkey_started: bool = False


def get_hotkey_state() -> dict[str, Any]:
    return {"seq": _hotkey_counter, "hotkey": _hotkey_label or "Alt+Space"}


def _bring_jarvis_browser_to_front() -> None:
    """Bring the browser window running J.A.R.V.I.S. to the foreground on Windows."""
    if os.name != "nt":
        return
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.restype = ctypes.c_int
        user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetWindowTextW.restype = ctypes.c_int
        user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.ShowWindow.restype = wintypes.BOOL
        user32.SetForegroundWindow.argtypes = [wintypes.HWND]
        user32.SetForegroundWindow.restype = wintypes.BOOL
        user32.IsIconic.argtypes = [wintypes.HWND]
        user32.IsIconic.restype = wintypes.BOOL

        target_hwnd = 0

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def _cb(hwnd, _lp):
            nonlocal target_hwnd
            n = user32.GetWindowTextLengthW(hwnd)
            if n > 0:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                if "J.A.R.V.I.S" in buf.value:
                    target_hwnd = int(hwnd)
                    return False
            return True

        user32.EnumWindows(_cb, 0)
        if target_hwnd:
            if user32.IsIconic(target_hwnd):
                user32.ShowWindow(target_hwnd, 9)
            user32.SetForegroundWindow(target_hwnd)
    except Exception:
        pass


def start_global_hotkey_listener() -> None:
    """Register global Windows hotkey (tries Alt+Space, falls back to Ctrl+Alt+J) in a background daemon thread."""
    global _hotkey_started
    if _hotkey_started or os.name != "nt":
        return
    _hotkey_started = True

    def _run():
        global _hotkey_counter, _hotkey_label
        try:
            import ctypes
            from ctypes import wintypes

            user32 = ctypes.WinDLL("user32", use_last_error=True)
            MOD_ALT = 0x0001
            MOD_CONTROL = 0x0002
            MOD_NOREPEAT = 0x4000
            VK_SPACE = 0x20
            VK_J = 0x4A
            WM_HOTKEY = 0x0312

            # Try Alt+Space first; if reserved by OS/another app, register Ctrl+Alt+J
            if user32.RegisterHotKey(None, 1, MOD_ALT | MOD_NOREPEAT, VK_SPACE):
                _hotkey_label = "Alt+Space"
            elif user32.RegisterHotKey(None, 1, MOD_CONTROL | MOD_ALT | MOD_NOREPEAT, VK_J):
                _hotkey_label = "Ctrl+Alt+J"
            else:
                return

            print(f"[J.A.R.V.I.S.] Global hotkey active: {_hotkey_label}")
            msg = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                if msg.message == WM_HOTKEY and msg.wParam == 1:
                    _hotkey_counter += 1
                    _bring_jarvis_browser_to_front()
        except Exception as err:
            print(f"Global hotkey listener note: {err}")

    threading.Thread(target=_run, daemon=True).start()


# --- Natural Neural Voice (Edge-TTS, en-GB-RyanNeural) ---
DEFAULT_NEURAL_VOICE = os.getenv("JARVIS_VOICE", "en-GB-RyanNeural").strip() or "en-GB-RyanNeural"
_active_neural_voice: str = DEFAULT_NEURAL_VOICE

NEURAL_VOICES: dict[str, str] = {
    "en-GB-RyanNeural": "Jarvis (British Male)",
    "en-IN-PrabhatNeural": "Indian Male",
    "en-US-GuyNeural": "US Male",
    "en-GB-SoniaNeural": "British Female",
}


def get_voice() -> str:
    return _active_neural_voice


def set_voice(voice_id: str) -> str:
    global _active_neural_voice
    clean = str(voice_id or "").strip()
    if clean in NEURAL_VOICES:
        _active_neural_voice = clean
    return _active_neural_voice


def synthesize_neural_tts(text: str, voice: str | None = None) -> bytes | None:
    """Generate realistic neural MP3 audio via edge-tts (returns MP3 bytes or None if unavailable)."""
    clean = re.sub(r"[*_#~>`]+", " ", str(text or "")).strip()
    if not clean:
        return None
    try:
        import asyncio
        import edge_tts  # type: ignore[import-not-found]
    except Exception:
        return None

    chosen_voice = (voice or _active_neural_voice or DEFAULT_NEURAL_VOICE).strip() or "en-GB-RyanNeural"

    async def _gen() -> bytes:
        comm = edge_tts.Communicate(clean[:600], chosen_voice, rate="+4%")
        chunks: list[bytes] = []
        async for chunk in comm.stream():
            if chunk.get("type") == "audio" and chunk.get("data"):
                chunks.append(chunk["data"])
        return b"".join(chunks)

    try:
        loop = asyncio.new_event_loop()
        try:
            data = loop.run_until_complete(_gen())
            return data if data else None
        finally:
            loop.close()
    except Exception as err:
        print(f"Edge-TTS warning: {err}")
        return None
