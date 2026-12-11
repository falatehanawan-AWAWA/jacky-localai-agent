"""Jacky: a local AI assistant (Ollama + Tkinter) with SQLite memory and a configurable personality."""
import threading
import tkinter as tk
from tkinter import scrolledtext

import requests

import database
from state_engine import StateEngine

# Ollama endpoint and model
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "jacky"
HISTORY_LIMIT = 5  # how many past messages are sent back as context
REQUEST_TIMEOUT = 200
KEEP_LIVE = "20m"

# Strict factual rules, added on top of the personality prompt
FACT_RULES = (
    "Aturan mutlak yang harus kamu patuhi:\n"
    "1. Jika kamu tidak tahu atau tidak memiliki data pasti mengenai suatu fakta sejarah, tokoh, atau data spesifik, "
    "katakan secara jujur: 'Saya tidak memiliki informasi yang valid mengenai hal tersebut.'\n"
    "2. Jangan pernah menebak-nebak, mereka-reka, atau berhalusinasi tentang fakta atau data nyata.\n"
    "3. Jawablah dengan singkat, padat, dan langsung pada inti pertanyaan tanpa bertele-tele."
)


class JackyApp:

  def __init__(self, root):
    self.root = root
    self.root.title("JACKY : Local AI Assistant Prototype")
    self.root.geometry("700x500")
    self.root.configure(bg="#1e1e1e")

    self.state = StateEngine("personality.json")
    database.init_db()

    self.header_label = tk.Label(
        root,
        text=f"JACKY ({MODEL_NAME})",
        font=("Arial", 14, "bold"),
        fg="#00ffcc",
        bg="#1e1e1e",
    )
    self.header_label.pack(pady=10)

    self.chat_area = scrolledtext.ScrolledText(
        root, wrap=tk.WORD, bg="#121212", fg="#ffffff", font=("Consolas", 10)
    )
    self.chat_area.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
    self.chat_area.config(state=tk.DISABLED)

    self.input_frame = tk.Frame(root, bg="#1e1e1e")
    self.input_frame.pack(padx=10, pady=10, fill=tk.X)

    self.entry_field = tk.Entry(
        self.input_frame, font=("Consolas", 11), bg="#2d2d2d", fg="#ffffff"
    )
    self.entry_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
    self.entry_field.bind("<Return>", self.start_chat_thread)

    self.send_button = tk.Button(
        self.input_frame,
        text="Kirim",
        command=self.start_chat_thread,
        bg="#00ffcc",
        fg="#000000",
        font=("Arial", 10, "bold"),
    )
    self.send_button.pack(side=tk.RIGHT)

    self.clear_button = tk.Button(
        self.input_frame,
        text="Hapus Memori",
        command=self.clear_memory,
        bg="#444444",
        fg="#ffffff",
        font=("Arial", 9),
    )
    self.clear_button.pack(side=tk.RIGHT, padx=(0, 8))

    # Show the last messages restored from SQLite
    restored = database.get_recent_messages(HISTORY_LIMIT)
    for msg in restored:
      who = "Anda" if msg["role"] == "user" else "JACKY"
      self.append_chat(f"[{who}]: {msg['content']}")
    self.append_chat(
        f"[Sistem]: Model {MODEL_NAME} siap. {len(restored)} pesan dipulihkan dari memori.\n"
    )

  def append_chat(self, message):
    self.chat_area.config(state=tk.NORMAL)
    self.chat_area.insert(tk.END, message + "\n")
    self.chat_area.see(tk.END)
    self.chat_area.config(state=tk.DISABLED)

  def clear_memory(self):
    database.clear_history()
    self.append_chat("[Sistem]: Memori percakapan dihapus.\n")

  def build_messages(self):
    """System prompt (personality + rules) followed by recent history from SQLite."""
    system_prompt = self.state.get_dynamic_prompt() + "\n" + FACT_RULES
    return [{"role": "system", "content": system_prompt}] + database.get_recent_messages(HISTORY_LIMIT)

  def start_chat_thread(self, event=None):
    threading.Thread(target=self.send_message, daemon=True).start()

  def send_message(self):
    user_input = self.entry_field.get().strip()
    if not user_input:
      return

    self.root.after(0, lambda: self.entry_field.delete(0, tk.END))
    self.root.after(0, lambda: self.append_chat(f"[Anda]: {user_input}"))

    self.state.update_state(user_input)
    database.save_message("user", user_input)

    payload = {
        "model": MODEL_NAME,
        "messages": self.build_messages(),
        "stream": False,
        "options": {"temperature": 0.0, "top_p": 0.1},
    }

    try:
      response = requests.post(OLLAMA_URL, json=payload, timeout=180)

      if response.status_code == 200:
        reply = response.json().get("message", {}).get("content", "").strip()
        database.save_message("assistant", reply)
        self.root.after(0, lambda: self.append_chat(f"[JACKY]: {reply}\n"))
      else:
        err_msg = f"[JACKY]: Error dari server Ollama (Kode: {response.status_code})\n"
        self.root.after(0, lambda: self.append_chat(err_msg))

    except requests.exceptions.ConnectionError:
      err_msg = "[JACKY]: Gagal terhubung ke Ollama. Pastikan aplikasi Ollama aktif.\n"
      self.root.after(0, lambda: self.append_chat(err_msg))
    except requests.exceptions.Timeout:
      err_msg = "[JACKY]: Waktu koneksi habis (Timeout).\n"
      self.root.after(0, lambda: self.append_chat(err_msg))


if __name__ == "__main__":
  root = tk.Tk()
  app = JackyApp(root)
  root.mainloop()
