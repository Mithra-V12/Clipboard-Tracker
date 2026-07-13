# 📋 Clipboard Keeper — Real-Time Clipboard Monitoring & History Manager

A lightweight Python desktop utility that continuously monitors your system clipboard, saves every copied item with a timestamp, and lets you restore or manage your clipboard history through a simple Tkinter GUI. Never lose a copied snippet again.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🖼️ Preview

**Main window**
![Clipboard Keeper main window](screenshots/main_window.png)

**With multiple copied items**
![Clipboard Keeper with multiple items](screenshots/multiple_items.png)

---

## ✨ Features

- **Real-time monitoring** — checks the clipboard every 0.5 seconds using a background daemon thread
- **Timestamped history** — every copied item is logged with `HH:MM:SS`
- **Double-click restore** — instantly copy any historical item back to the clipboard
- **Delete individual items** — remove single entries, including via the `Delete` key
- **Clear all** — wipe the entire history with a confirmation prompt
- **Save / Load to JSON** — export or import your clipboard history as a `.json` file
- **Auto-restore on startup** — reloads today's history from a local backup file
- **Auto-clear at midnight** — automatically clears history daily, with a backup saved first
- **Always-on-top window** — stays visible while you work
- **Low resource usage** — ~0–5% CPU, ~25–30 MB RAM

---

## 🛠️ Tech Stack

| Component | Library |
|---|---|
| GUI | `tkinter` |
| Background monitoring | `threading` |
| Timing / intervals | `time` |
| Data persistence | `json` |
| Timestamps | `datetime` |
| File operations | `os` |

All libraries are part of the Python standard library — **no external dependencies required**.

---

## 📋 Requirements

- Python 3.8 or higher (developed and tested on Python 3.13)
- Windows, Linux, or macOS
- No additional pip installs needed

---

## 🚀 Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/clipboard-keeper.git
   cd clipboard-keeper
   ```

2. **Run the application**
   ```bash
   python clipboard_tracker.py
   ```

3. **Use it**
   - Copy any text as usual (`Ctrl+C`) — it will appear in the history list
   - Double-click an entry to copy it back to your clipboard
   - Use the buttons to delete items, clear all, or save/load history to a JSON file

---

## 📂 Project Structure

```
clipboard-keeper/
│── clipboard_tracker.py          # Main source code
├── clipboard_backup_YYYYMMDD.json  # Auto-generated daily backup (created at runtime)
├── screenshots/                  # Output screenshots
└── README.md
```

---

## 🧠 How It Works

- The **main thread** runs the Tkinter GUI and handles all user interactions.
- A **daemon background thread** polls the system clipboard every 0.5 seconds.
- New, non-duplicate clipboard content is timestamped and inserted into an in-memory history list, then reflected in the GUI via a thread-safe `window.after(0, ...)` call.
- History is periodically persisted to JSON, and a full backup is written automatically at midnight (with the in-memory list cleared afterward) and on program exit.

---

## 🧪 Testing

15 functional test cases were executed covering copy detection, duplicate handling, restore, delete, clear-all, save/load, long text truncation, special characters, and program restart — all passed (100% success rate). See the full project report for detailed test case tables.

---

## 🚧 Known Limitations

- Only plain text is supported (no images or files)
- No built-in search across history
- No cloud sync or encryption
- Must be started manually (not yet registered as a startup app)

---

## 🔭 Future Enhancements

- Search bar to filter clipboard history
- System tray icon (minimize instead of closing)
- Auto-start with the OS
- Global keyboard shortcut (e.g. `Ctrl+Shift+V`)
- Image clipboard support via Pillow
- AES-256 encryption for saved history
- Pin important items to exclude them from auto-clear
- Dark mode
- Optional hardware integrations (Raspberry Pi Pico button, OLED display, voice control, Wi-Fi/Bluetooth clipboard sharing between devices)

---

## 👤 Author

**V. Mithra**
Department of Electronics and Communication Engineering,
Computer Software College, Minjur

---

## 📜 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgements

- Project Guide: Mr. T. Dhanushkumar
- Center Head: Mr. E. Boopathy
- Department of Electronics and Communication Engineering, Computer Software College, Minjur
