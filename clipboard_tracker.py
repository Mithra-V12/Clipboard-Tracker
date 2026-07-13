"""
Clipboard History Tracker - Professional Version
Saves everything you copy for 24 hours. Double-click to restore any item.
Auto-clears at midnight with backup. Never lose copied text again.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import time
import json
from datetime import datetime, timedelta
import os


class ClipboardKeeper:
    def __init__(self, window):
        self.window = window
        self.window.title("📋 Clipboard Keeper - Never Lose Copied Text")
        self.window.geometry("700x500")
        self.window.attributes('-topmost', True)

        # Data storage
        self.history = []      # Each item: (time_str, content, datetime_object)
        self.last_copied = ""  # Avoid duplicate entries
        self.start_time = datetime.now()

        # Setup the user interface
        self.setup_ui()

        # Start watching clipboard in background
        self.start_monitoring()

        # Schedule automatic cleanup at midnight
        self.schedule_daily_clear()

        # Restore today's history if computer was restarted
        self.restore_today_history()

    def setup_ui(self):
        """Build the entire user interface"""

        # === Header Section ===
        header_frame = tk.Frame(self.window, bg="#2c3e50")
        header_frame.pack(fill=tk.X)

        title = tk.Label(header_frame, text="📋 Clipboard Keeper",
                          font=("Arial", 16, "bold"),
                          fg="white", bg="#2c3e50", pady=10)
        title.pack()

        subtitle = tk.Label(header_frame,
                             text="Everything you copy is saved here for 24 hours",
                             fg="#ecf0f1", bg="#2c3e50", font=("Arial", 9))
        subtitle.pack()

        # === Instructions Section ===
        info_frame = tk.Frame(self.window, bg="#ecf0f1")
        info_frame.pack(fill=tk.X, padx=10, pady=5)

        info_text = tk.Label(info_frame,
                              text="💡 How to use:\n"
                                   " • Copy anything (Ctrl+C) normally - it appears below\n"
                                   " • Double-click any item to copy it again\n"
                                   " • History auto-clears every 24 hours\n"
                                   " • You can save history before it clears",
                              bg="#ecf0f1", fg="#2c3e50", justify=tk.LEFT, font=("Arial", 9))
        info_text.pack(pady=5)

        # === History List Section ===
        list_frame = tk.Frame(self.window)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set,
                                   font=("Consolas", 10),
                                   selectbackground="#3498db",
                                   selectforeground="white")
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)

        # Bind events
        self.listbox.bind('<Double-Button-1>', self.restore_selected)
        self.listbox.bind('<Delete>', self.delete_selected)

        # === Button Section ===
        button_frame = tk.Frame(self.window)
        button_frame.pack(pady=10, padx=10, fill=tk.X)

        # Row 1 - Main actions
        row1 = tk.Frame(button_frame)
        row1.pack(pady=2)

        tk.Button(row1, text="📋 Copy Selected",
                  command=self.restore_selected,
                  bg="#3498db", fg="white", padx=15, pady=5,
                  font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)

        tk.Button(row1, text="🗑️ Delete Selected",
                  command=self.delete_selected,
                  bg="#e74c3c", fg="white", padx=15, pady=5,
                  font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)

        tk.Button(row1, text="🧹 Clear All",
                  command=self.confirm_clear_all,
                  bg="#95a5a6", fg="white", padx=15, pady=5,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        # Row 2 - File operations
        row2 = tk.Frame(button_frame)
        row2.pack(pady=2)

        tk.Button(row2, text="💾 Save to File",
                  command=self.save_history,
                  bg="#27ae60", fg="white", padx=15, pady=5,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        tk.Button(row2, text="📂 Load from File",
                  command=self.load_history,
                  bg="#f39c12", fg="white", padx=15, pady=5,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        # === Status Bar ===
        self.status = tk.Label(self.window, text="✅ Ready - Monitoring clipboard...",
                                bd=1, relief=tk.SUNKEN, anchor=tk.W,
                                font=("Arial", 9), bg="#f8f9fa")
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        # === Auto-clear Indicator ===
        self.clear_indicator = tk.Label(self.window, text="⏰ Auto-clear in 24 hours",
                                         font=("Arial", 8), fg="#7f8c8d")
        self.clear_indicator.pack(side=tk.BOTTOM, pady=2)

    def get_clipboard(self):
        """Safely read current clipboard content"""
        try:
            return self.window.clipboard_get()
        except Exception:
            return None

    def add_to_history(self, content):
        """Add a new copied item to history"""
        if not content or content == self.last_copied:
            return

        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")

        # Prepare display text (shorten if too long)
        display = content[:70]
        if len(content) > 70:
            display += "..."
        display = display.replace('\n', '↵ ').replace('\r', '')

        # Store in memory
        self.history.insert(0, (time_str, content, now))

        # Show in listbox
        self.listbox.insert(0, f"[{time_str}] {display}")

        self.last_copied = content

        # Update status
        self.update_status(f"✓ Copied at {time_str} | Total: {len(self.history)} items")

        # Auto-scroll to top to show newest item
        self.listbox.see(0)

    def start_monitoring(self):
        """Start background thread to watch clipboard"""
        def watch():
            while True:
                try:
                    current = self.get_clipboard()
                    if current and current != self.last_copied:
                        self.window.after(0, lambda c=current: self.add_to_history(c))
                except Exception:
                    pass
                time.sleep(0.5)  # Check twice per second

        thread = threading.Thread(target=watch, daemon=True)
        thread.start()

    def restore_selected(self, event=None):
        """Copy selected item back to clipboard"""
        selected = self.listbox.curselection()
        if not selected:
            messagebox.showinfo("No Selection", "Please click on an item first")
            return

        index = selected[0]
        time_str, content, dt = self.history[index]

        # Copy to clipboard
        self.window.clipboard_clear()
        self.window.clipboard_append(content)

        self.update_status(f"📋 Restored: {content[:50]}...")

        # Visual feedback - flash status bar
        self.status.config(bg="#d4efdf")
        self.window.after(500, lambda: self.status.config(bg="#f8f9fa"))

    def delete_selected(self, event=None):
        """Delete selected item from history"""
        selected = self.listbox.curselection()
        if not selected:
            return

        index = selected[0]
        time_str, content, dt = self.history[index]

        if messagebox.askyesno("Confirm Delete", f"Delete this item?\n\n{content[:100]}"):
            del self.history[index]
            self.listbox.delete(index)
            self.update_status(f"🗑️ Deleted item from {time_str}")

    def confirm_clear_all(self):
        """Ask confirmation before clearing everything"""
        if messagebox.askyesno("Clear All",
                                "⚠️ This will delete ALL saved items.\n\n"
                                "Save to file first if you want to keep them.\n\n"
                                "Continue?"):
            self.clear_all()

    def clear_all(self):
        """Clear entire history"""
        self.history.clear()
        self.listbox.delete(0, tk.END)
        self.last_copied = ""
        self.update_status("🧹 All history cleared")

    def save_history(self):
        """Save history to JSON file"""
        if not self.history:
            messagebox.showinfo("Nothing to Save", "History is empty. Copy something first!")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"clipboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        if filename:
            try:
                save_data = []
                for time_str, content, dt in self.history:
                    save_data.append({
                        "time": time_str,
                        "datetime": dt.isoformat(),
                        "content": content
                    })

                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(save_data, f, indent=2, ensure_ascii=False)

                self.update_status(f"💾 Saved {len(self.history)} items")
                messagebox.showinfo("Success", f"Saved {len(self.history)} items!")
            except Exception as e:
                messagebox.showerror("Save Failed", f"Error: {e}")

    def load_history(self):
        """Load history from JSON file"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    load_data = json.load(f)

                if messagebox.askyesno("Load History",
                                        f"Load {len(load_data)} items?\n\nThis will ADD to current history."):

                    for item in load_data:
                        dt = datetime.fromisoformat(item['datetime'])
                        self.history.append((item['time'], item['content'], dt))
                        display = item['content'][:70].replace('\n', ' ')
                        if len(item['content']) > 70:
                            display += "..."
                        self.listbox.insert(tk.END, f"[{item['time']}] {display}")

                    self.update_status(f"📂 Loaded {len(load_data)} items")
                    messagebox.showinfo("Success", f"Added {len(load_data)} items!")
            except Exception as e:
                messagebox.showerror("Load Failed", f"Error: {e}")

    def restore_today_history(self):
        """Auto-restore today's history from backup file"""
        today_file = f"clipboard_backup_{datetime.now().strftime('%Y%m%d')}.json"

        try:
            with open(today_file, 'r', encoding='utf-8') as f:
                saved = json.load(f)

            for item in saved:
                dt = datetime.fromisoformat(item['datetime'])
                if dt.date() == datetime.now().date():
                    self.history.append((item['time'], item['content'], dt))
                    display = item['content'][:70].replace('\n', ' ')
                    if len(item['content']) > 70:
                        display += "..."
                    self.listbox.insert(tk.END, f"[{item['time']}] {display}")

            if self.history:
                self.update_status(f"🔄 Restored {len(self.history)} items from today")
        except FileNotFoundError:
            pass

    def schedule_daily_clear(self):
        """Schedule auto-clear at midnight"""
        now = datetime.now()
        midnight = datetime(now.year, now.month, now.day) + timedelta(days=1)
        seconds_until = (midnight - now).total_seconds()

        self.window.after(int(seconds_until * 1000), self.daily_clear)

        # Update indicator
        hours_left = seconds_until / 3600
        self.clear_indicator.config(text=f"⏰ Auto-clear at midnight ({hours_left:.1f} hours from now)")

    def daily_clear(self):
        """Clear at midnight and create backup"""
        # Save today's history before clearing
        if self.history:
            backup_file = f"clipboard_backup_{datetime.now().strftime('%Y%m%d')}.json"
            save_data = []
            for time_str, content, dt in self.history:
                save_data.append({
                    "time": time_str,
                    "datetime": dt.isoformat(),
                    "content": content
                })

            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)

        # Clear everything
        self.history.clear()
        self.listbox.delete(0, tk.END)
        self.last_copied = ""

        self.update_status("🔄 Auto-cleared at midnight - Starting fresh!")
        messagebox.showinfo("Daily Reset", "Clipboard history has been cleared for the new day.")

        # Schedule next midnight
        self.schedule_daily_clear()

    def update_status(self, message):
        """Update status bar message"""
        self.status.config(text=f"✅ {message}")


def on_closing(app):
    """Save history before closing"""
    try:
        backup_file = f"clipboard_backup_{datetime.now().strftime('%Y%m%d')}.json"
        save_data = []
        for time_str, content, dt in app.history:
            save_data.append({
                "time": time_str,
                "datetime": dt.isoformat(),
                "content": content
            })
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass

    if messagebox.askokcancel("Quit", "Close Clipboard Keeper?\n\nYour history will be saved for tomorrow."):
        app.window.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ClipboardKeeper(root)
    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(app))
    root.mainloop()
