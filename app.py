"""
Phone Remote - phone ke browser se laptop control karo.

Chalane ka tareeqa:
    pip install -r requirements.txt
    python app.py

Phir terminal mein jo link aur PIN aaye, wo phone ke browser mein kholo.
Phone aur laptop ek hi WiFi par hone chahiye.
"""

import os
import platform
import secrets
import socket
import subprocess

import pyautogui
from flask import Flask, jsonify, render_template_string, request

# ---------------- Settings ----------------
PORT = 5000
MOUSE_SPEED = 1.8          # touchpad ki speed (barha/ghata sakte hain)
SCROLL_SPEED = 1.0
PIN = os.environ.get("REMOTE_PIN") or f"{secrets.randbelow(10000):04d}"

pyautogui.PAUSE = 0        # har command ke baad ruk-na nahi (smooth mouse)
pyautogui.FAILSAFE = False # corner mein mouse jaane par program band na ho

app = Flask(__name__)

# Phone se aane wale button -> laptop ki keys
KEY_ACTIONS = {
    "vol_up": ["volumeup"],
    "vol_down": ["volumedown"],
    "mute": ["volumemute"],
    "play_pause": ["playpause"],
    "next_track": ["nexttrack"],
    "prev_track": ["prevtrack"],
    "space": ["space"],          # YouTube pause/play
    "left": ["left"],            # slide peeche / video 5 sec peeche
    "right": ["right"],          # slide aage / video 5 sec aage
    "up": ["up"],
    "down": ["down"],
    "enter": ["enter"],
    "esc": ["esc"],
    "backspace": ["backspace"],
    "fullscreen": ["f"],         # YouTube / VLC fullscreen
    "f5": ["f5"],                # PowerPoint slideshow shuru
}

HOTKEY_ACTIONS = {
    "alt_tab": ["alt", "tab"],
    "close_window": ["alt", "f4"],
    "show_desktop": ["win", "d"],
    "new_tab": ["ctrl", "t"],
    "close_tab": ["ctrl", "w"],
}


def get_local_ip():
    """Laptop ka WiFi IP nikaalna (koi data bahar nahi jaata)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def system_command(name):
    os_name = platform.system()
    if name == "shutdown":
        cmd = {"Windows": "shutdown /s /t 5",
               "Darwin": "osascript -e 'tell app \"System Events\" to shut down'"
               }.get(os_name, "shutdown -h now")
    elif name == "sleep":
        cmd = {"Windows": "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
               "Darwin": "pmset sleepnow"}.get(os_name, "systemctl suspend")
    elif name == "lock":
        cmd = {"Windows": "rundll32.exe user32.dll,LockWorkStation",
               "Darwin": "pmset displaysleepnow"}.get(os_name, "loginctl lock-session")
    else:
        return False
    subprocess.Popen(cmd, shell=True)
    return True


@app.before_request
def check_pin():
    if request.path.startswith("/api/") and request.headers.get("X-Pin") != PIN:
        return jsonify(ok=False, error="Ghalat PIN"), 401


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.post("/api/check")
def check():
    return jsonify(ok=True)


@app.post("/api/move")
def move():
    d = request.get_json(force=True)
    pyautogui.moveRel(float(d.get("dx", 0)) * MOUSE_SPEED,
                      float(d.get("dy", 0)) * MOUSE_SPEED)
    return jsonify(ok=True)


@app.post("/api/click")
def click():
    button = request.get_json(force=True).get("button", "left")
    if button == "double":
        pyautogui.doubleClick()
    elif button in ("left", "right", "middle"):
        pyautogui.click(button=button)
    return jsonify(ok=True)


@app.post("/api/scroll")
def scroll():
    dy = float(request.get_json(force=True).get("dy", 0))
    pyautogui.scroll(int(-dy * SCROLL_SPEED))
    return jsonify(ok=True)


@app.post("/api/key")
def key():
    action = request.get_json(force=True).get("action")
    if action in KEY_ACTIONS:
        pyautogui.press(KEY_ACTIONS[action][0])
    elif action in HOTKEY_ACTIONS:
        pyautogui.hotkey(*HOTKEY_ACTIONS[action])
    else:
        return jsonify(ok=False, error="Unknown action"), 400
    return jsonify(ok=True)


@app.post("/api/type")
def type_text():
    text = request.get_json(force=True).get("text", "")
    pyautogui.write(text, interval=0.01)
    return jsonify(ok=True)


@app.post("/api/system")
def system():
    name = request.get_json(force=True).get("name")
    if not system_command(name):
        return jsonify(ok=False, error="Unknown command"), 400
    return jsonify(ok=True)


PAGE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>Phone Remote</title>
<style>
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body { margin: 0; font-family: system-ui, sans-serif; background: #111418; color: #e8eaed;
         user-select: none; -webkit-user-select: none; }
  header { padding: 12px 16px; display: flex; justify-content: space-between; align-items: center; }
  header h1 { font-size: 18px; margin: 0; }
  #status { font-size: 12px; color: #8ab4f8; }
  .tabs { display: flex; gap: 6px; padding: 0 12px 10px; }
  .tabs button { flex: 1; }
  .panel { display: none; padding: 0 12px 20px; }
  .panel.active { display: block; }
  button { background: #232830; color: #e8eaed; border: 1px solid #333a44; border-radius: 12px;
           padding: 14px 8px; font-size: 15px; touch-action: manipulation; }
  button:active { background: #3a4250; }
  .tabs button.on { background: #8ab4f8; color: #111; border-color: #8ab4f8; }
  .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 8px; }
  .grid2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 8px; }
  #pad { height: 55vh; background: #1b1f26; border: 1px solid #333a44; border-radius: 16px;
         touch-action: none; display: flex; align-items: center; justify-content: center;
         color: #5f6672; font-size: 13px; text-align: center; margin-bottom: 8px; }
  h3 { font-size: 13px; color: #9aa0a6; margin: 14px 2px 8px; font-weight: 500; }
  input { width: 100%; padding: 14px; border-radius: 12px; border: 1px solid #333a44;
          background: #1b1f26; color: #e8eaed; font-size: 16px; margin-bottom: 8px; }
  .danger { border-color: #6b2b2b; color: #f28b82; }
  .danger.armed { background: #c5221f; color: #fff; }
  #login { padding: 40px 20px; text-align: center; }
</style>
</head>
<body>

<div id="login">
  <h2>Phone Remote</h2>
  <p>Laptop ke terminal mein jo PIN likha hai wo daalein</p>
  <input id="pinInput" inputmode="numeric" maxlength="8" placeholder="PIN">
  <button style="width:100%" onclick="login()">Connect</button>
  <p id="loginErr" style="color:#f28b82"></p>
</div>

<div id="app" style="display:none">
  <header><h1>Phone Remote</h1><span id="status">Connected</span></header>
  <div class="tabs">
    <button class="on" data-tab="mouse">Mouse</button>
    <button data-tab="media">Media</button>
    <button data-tab="keys">Keys</button>
    <button data-tab="system">System</button>
  </div>

  <div class="panel active" id="mouse">
    <div id="pad">Ungli chalao = mouse<br>Tap = click &nbsp;·&nbsp; 2 ungliyan = scroll</div>
    <div class="grid">
      <button onclick="clickBtn('left')">Left</button>
      <button onclick="clickBtn('double')">Double</button>
      <button onclick="clickBtn('right')">Right</button>
    </div>
  </div>

  <div class="panel" id="media">
    <h3>Volume</h3>
    <div class="grid">
      <button onclick="key('vol_down')">Vol −</button>
      <button onclick="key('mute')">Mute</button>
      <button onclick="key('vol_up')">Vol +</button>
    </div>
    <h3>Music / Video</h3>
    <div class="grid">
      <button onclick="key('prev_track')">⏮ Prev</button>
      <button onclick="key('play_pause')">⏯ Play</button>
      <button onclick="key('next_track')">Next ⏭</button>
    </div>
    <h3>YouTube</h3>
    <div class="grid">
      <button onclick="key('left')">⏪ 5s</button>
      <button onclick="key('space')">Pause</button>
      <button onclick="key('right')">5s ⏩</button>
    </div>
    <div class="grid2">
      <button onclick="key('fullscreen')">Fullscreen</button>
      <button onclick="key('esc')">Esc</button>
    </div>
    <h3>Slides (PowerPoint / PDF)</h3>
    <div class="grid">
      <button onclick="key('left')">◀ Peeche</button>
      <button onclick="key('f5')">Start</button>
      <button onclick="key('right')">Aage ▶</button>
    </div>
  </div>

  <div class="panel" id="keys">
    <h3>Type karo</h3>
    <input id="textInput" placeholder="Yahan likho, laptop par type hoga">
    <div class="grid2">
      <button onclick="sendText()">Send</button>
      <button onclick="key('enter')">Enter ↵</button>
    </div>
    <h3>Arrows</h3>
    <div class="grid">
      <span></span><button onclick="key('up')">▲</button><span></span>
      <button onclick="key('left')">◀</button>
      <button onclick="key('down')">▼</button>
      <button onclick="key('right')">▶</button>
    </div>
    <div class="grid">
      <button onclick="key('backspace')">⌫</button>
      <button onclick="key('space')">Space</button>
      <button onclick="key('esc')">Esc</button>
    </div>
    <h3>Shortcuts</h3>
    <div class="grid2">
      <button onclick="key('alt_tab')">Alt + Tab</button>
      <button onclick="key('show_desktop')">Desktop</button>
      <button onclick="key('new_tab')">New Tab</button>
      <button onclick="key('close_tab')">Close Tab</button>
      <button onclick="key('close_window')">Close Window</button>
    </div>
  </div>

  <div class="panel" id="system">
    <h3>Do dafa tap karein (ghalti se na dabe)</h3>
    <div class="grid2">
      <button class="danger" onclick="sys(this,'lock')">🔒 Lock</button>
      <button class="danger" onclick="sys(this,'sleep')">😴 Sleep</button>
    </div>
    <button class="danger" style="width:100%" onclick="sys(this,'shutdown')">⏻ Shutdown</button>
  </div>
</div>

<script>
let PIN = localStorage.getItem('remotePin') || '';
const statusEl = document.getElementById('status');

async function api(path, body) {
  try {
    const r = await fetch('/api/' + path, {
      method: 'POST',
      headers: {'Content-Type': 'application/json', 'X-Pin': PIN},
      body: JSON.stringify(body || {})
    });
    if (r.status === 401) { showLogin('PIN ghalat hai'); return false; }
    statusEl.textContent = 'Connected'; statusEl.style.color = '#8ab4f8';
    return r.ok;
  } catch (e) {
    statusEl.textContent = 'Disconnected'; statusEl.style.color = '#f28b82';
    return false;
  }
}

function showLogin(msg) {
  document.getElementById('app').style.display = 'none';
  document.getElementById('login').style.display = 'block';
  document.getElementById('loginErr').textContent = msg || '';
}
async function login() {
  PIN = document.getElementById('pinInput').value.trim();
  if (await api('check')) {
    localStorage.setItem('remotePin', PIN);
    document.getElementById('login').style.display = 'none';
    document.getElementById('app').style.display = 'block';
  }
}
if (PIN) { document.getElementById('pinInput').value = PIN; login(); }

// Tabs
document.querySelectorAll('.tabs button').forEach(b => b.onclick = () => {
  document.querySelectorAll('.tabs button').forEach(x => x.classList.remove('on'));
  document.querySelectorAll('.panel').forEach(x => x.classList.remove('active'));
  b.classList.add('on');
  document.getElementById(b.dataset.tab).classList.add('active');
});

const key = a => { navigator.vibrate && navigator.vibrate(15); api('key', {action: a}); };
const clickBtn = b => { navigator.vibrate && navigator.vibrate(15); api('click', {button: b}); };
function sendText() {
  const el = document.getElementById('textInput');
  if (el.value) { api('type', {text: el.value}); el.value = ''; }
}

// System buttons: pehla tap "arm", doosra tap chalaye
function sys(btn, name) {
  if (btn.classList.contains('armed')) {
    btn.classList.remove('armed'); api('system', {name});
  } else {
    btn.classList.add('armed');
    setTimeout(() => btn.classList.remove('armed'), 3000);
  }
}

// ---------- Touchpad ----------
const pad = document.getElementById('pad');
let last = null, moved = 0, startTime = 0, fingers = 0;
let pendX = 0, pendY = 0, pendScroll = 0, sending = false;

function flush() {
  if (sending) return;
  if (pendX || pendY) {
    sending = true;
    const dx = pendX, dy = pendY; pendX = pendY = 0;
    api('move', {dx, dy}).finally(() => { sending = false; });
  } else if (Math.abs(pendScroll) >= 1) {
    sending = true;
    const dy = pendScroll; pendScroll = 0;
    api('scroll', {dy}).finally(() => { sending = false; });
  }
}
setInterval(flush, 16);

pad.addEventListener('touchstart', e => {
  e.preventDefault();
  fingers = e.touches.length;
  const t = e.touches[0];
  last = {x: t.clientX, y: t.clientY};
  moved = 0; startTime = Date.now();
}, {passive: false});

pad.addEventListener('touchmove', e => {
  e.preventDefault();
  const t = e.touches[0];
  const dx = t.clientX - last.x, dy = t.clientY - last.y;
  last = {x: t.clientX, y: t.clientY};
  moved += Math.abs(dx) + Math.abs(dy);
  if (e.touches.length >= 2) pendScroll += dy / 3;
  else { pendX += dx; pendY += dy; }
}, {passive: false});

pad.addEventListener('touchend', e => {
  e.preventDefault();
  if (e.touches.length > 0) return;
  if (moved < 8 && Date.now() - startTime < 250) {
    clickBtn(fingers >= 2 ? 'right' : 'left');   // 1 ungli tap = left, 2 = right click
  }
}, {passive: false});
</script>
</body>
</html>
"""


if __name__ == "__main__":
    ip = get_local_ip()
    url = f"http://{ip}:{PORT}"
    print("\n" + "=" * 46)
    print("  Phone Remote chal raha hai!")
    print(f"  Phone ke browser mein kholo:  {url}")
    print(f"  PIN:  {PIN}")
    print("  (Phone aur laptop ek hi WiFi par hon)")
    print("=" * 46)
    try:
        import qrcode
        qr = qrcode.QRCode(border=1)
        qr.add_data(url)
        qr.print_ascii(invert=True)
        print("  Ya phone camera se ye QR scan karo\n")
    except ImportError:
        pass
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)
