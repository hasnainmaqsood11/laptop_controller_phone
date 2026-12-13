# Phone Remote 📱 → 💻

Phone ke browser se laptop control karo: mouse, volume, YouTube, slides, typing aur shutdown.

## Setup (sirf pehli dafa)

1. Python install hona chahiye (3.8 ya naya). Check: `python --version`
2. Is folder mein terminal kholo aur ye chalao:
   ```
   pip install -r requirements.txt
   ```

## Chalana

```
python app.py
```

Terminal mein kuch aisa aayega:
```
  Phone ke browser mein kholo:  http://192.168.1.5:5000
  PIN:  4821
```
Phone par wo link kholo (ya QR scan karo), PIN daalo. Bas, ho gaya!

## Features

| Tab | Kya kar sakte hain |
|---|---|
| Mouse | Touchpad: ungli chalao = mouse, tap = click, 2 ungliyon se tap = right click, 2 ungliyon se upar/neeche = scroll |
| Media | Volume +/−, mute, play/pause, next/prev, YouTube 5 sec aage/peeche, fullscreen, slides aage/peeche |
| Keys | Phone se text type karo, arrows, Alt+Tab, tabs kholna/band karna |
| System | Lock, Sleep, Shutdown (do dafa tap karna parta hai) |

## Masle aur hal

- **Phone par page nahi khul raha:** Phone aur laptop ek hi WiFi par hon. Windows Firewall ka popup aaye to "Allow" karein (Private network).
- **Mouse slow/fast hai:** `app.py` mein `MOUSE_SPEED` badlein.
- **Har dafa naya PIN nahi chahiye:** Windows par `set REMOTE_PIN=1234` aur Mac/Linux par `export REMOTE_PIN=1234` chala kar phir `python app.py` chalayein.
- **Mac par mouse nahi chal raha:** System Settings → Privacy & Security → Accessibility mein Terminal ko allow karein.
- **Band karna:** terminal mein `Ctrl + C`.

## Aage kya add kar sakte hain (practice ke liye)

- Laptop ki screen ka live screenshot phone par dikhana (`pyautogui.screenshot()`)
- Battery % dikhana (`psutil`)
- Apps kholne ke buttons (Chrome, VS Code), jaise `subprocess.Popen("start chrome", shell=True)`
- Brightness control (`screen-brightness-control` library)
