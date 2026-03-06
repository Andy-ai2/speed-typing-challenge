import tkinter as tk
from tkinter import messagebox
import random
import time


class SpeedTypingGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Speed Typing Challenge")
        self.root.geometry("720x560")
        self.root.configure(bg="#dbe7f3")
        self.root.resizable(False, False)

        self.word_pools = {
            "Normal": [
                "apple",
                "banana",
                "window",
                "python",
                "keyboard",
                "happy",
                "orange",
                "school",
                "friend",
                "garden",
            ],
            "Hard": [
                "binary search",
                "linked list",
                "cloud storage",
                "data mining",
                "machine learning",
                "object oriented",
                "virtual memory",
                "source control",
            ],
            "Nightmare": [
                "Practice makes perfect.",
                "Accuracy is more important than raw speed.",
                "Programming requires patience and logic.",
                "Typing quickly is useless without precision.",
                "Consistency is the key to improvement.",
            ],
        }

        self.time_limits = {
            "Normal": 10,
            "Hard": 10,
            "Nightmare": 15,
        }

        self.total_rounds = 5
        self.current_round = 0
        self.current_word = ""
        self.current_difficulty = "Normal"
        self.current_time_limit = 10

        self.game_running = False
        self.timer_job = None
        self.round_start_time = None
        self.time_left = 0.0

        self.total_correct = 0
        self.total_chars = 0
        self.total_time_spent = 0.0

        self.used_words = []

        self.difficulty_var = tk.StringVar(value="Normal")

        self.build_ui()

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="Speed Typing Challenge",
            font=("Arial", 26, "bold"),
            bg="#dbe7f3",
            fg="#1f2a36",
        )
        title.pack(pady=(20, 10))

        top_frame = tk.Frame(self.root, bg="#dbe7f3")
        top_frame.pack(pady=10)

        diff_label = tk.Label(
            top_frame,
            text="Difficulty:",
            font=("Arial", 13, "bold"),
            bg="#dbe7f3",
        )
        diff_label.grid(row=0, column=0, padx=8)

        self.btn_normal = tk.Radiobutton(
            top_frame,
            text="Normal",
            variable=self.difficulty_var,
            value="Normal",
            font=("Arial", 12),
            bg="#dbe7f3",
            activebackground="#dbe7f3",
        )
        self.btn_normal.grid(row=0, column=1, padx=4)

        self.btn_hard = tk.Radiobutton(
            top_frame,
            text="Hard",
            variable=self.difficulty_var,
            value="Hard",
            font=("Arial", 12),
            bg="#dbe7f3",
            activebackground="#dbe7f3",
        )
        self.btn_hard.grid(row=0, column=2, padx=4)

        self.btn_nightmare = tk.Radiobutton(
            top_frame,
            text="Nightmare",
            variable=self.difficulty_var,
            value="Nightmare",
            font=("Arial", 12),
            bg="#dbe7f3",
            activebackground="#dbe7f3",
        )
        self.btn_nightmare.grid(row=0, column=3, padx=4)

        rounds_label = tk.Label(
            top_frame,
            text="Rounds:",
            font=("Arial", 13, "bold"),
            bg="#dbe7f3",
        )
        rounds_label.grid(row=1, column=0, pady=10)

        self.entry_rounds = tk.Entry(
            top_frame, width=6, font=("Arial", 12), justify="center"
        )
        self.entry_rounds.grid(row=1, column=1, padx=6)
        self.entry_rounds.insert(0, "5")

        self.btn_start = tk.Button(
            top_frame,
            text="Start Game",
            font=("Arial", 13, "bold"),
            width=12,
            bg="#2d2d2d",
            fg="white",
            command=self.start_game,
        )
        self.btn_start.grid(row=1, column=2, columnspan=2, padx=10)

        status_frame = tk.Frame(self.root, bg="#dbe7f3")
        status_frame.pack(pady=10)

        self.label_round = tk.Label(
            status_frame,
            text="Round: 0/5",
            font=("Arial", 13, "bold"),
            bg="#dbe7f3",
            fg="#233142",
        )
        self.label_round.grid(row=0, column=0, padx=20)

        self.label_time = tk.Label(
            status_frame,
            text="Time: --",
            font=("Arial", 13, "bold"),
            bg="#dbe7f3",
            fg="#233142",
        )
        self.label_time.grid(row=0, column=1, padx=20)

        self.label_score = tk.Label(
            status_frame,
            text="Correct: 0",
            font=("Arial", 13, "bold"),
            bg="#dbe7f3",
            fg="#233142",
        )
        self.label_score.grid(row=0, column=2, padx=20)

        word_title = tk.Label(
            self.root,
            text="Target Text",
            font=("Arial", 11, "bold"),
            bg="#dbe7f3",
            fg="#44576b",
        )
        word_title.pack(pady=(18, 4))

        self.text_word = tk.Text(
            self.root,
            width=42,
            height=3,
            font=("Consolas", 22, "bold"),
            wrap="word",
            bd=0,
            relief="flat",
            bg="#dbe7f3",
            fg="#1f2a36",
            highlightthickness=0,
        )
        self.text_word.pack(pady=(0, 10))
        self.text_word.config(state="disabled")

        # 逐字變色樣式
        self.text_word.tag_config("correct", foreground="#1f9d55")
        self.text_word.tag_config("wrong", foreground="#d62828")
        self.text_word.tag_config("pending", foreground="#1f2a36")
        self.text_word.tag_config("done", foreground="#6c757d")

        self.entry_input = tk.Entry(
            self.root,
            font=("Consolas", 18),
            width=32,
            justify="center",
            state="disabled",
        )
        self.entry_input.pack(pady=18)
        self.entry_input.bind("<Return>", self.check_answer)
        self.entry_input.bind("<KeyRelease>", self.update_colored_text)

        self.label_result = tk.Label(
            self.root,
            text="",
            font=("Arial", 14, "bold"),
            bg="#dbe7f3",
            fg="#2f4858",
            height=3,
        )
        self.label_result.pack(pady=15)

        bottom_frame = tk.Frame(self.root, bg="#dbe7f3")
        bottom_frame.pack(pady=10)

        self.btn_submit = tk.Button(
            bottom_frame,
            text="Submit",
            font=("Arial", 12, "bold"),
            width=10,
            command=self.check_answer,
            state="disabled",
        )
        self.btn_submit.grid(row=0, column=0, padx=10)

        self.btn_restart = tk.Button(
            bottom_frame,
            text="Restart",
            font=("Arial", 12, "bold"),
            width=10,
            command=self.reset_to_idle,
        )
        self.btn_restart.grid(row=0, column=1, padx=10)

        self.show_word_message("請先選擇難度與回合數，再按 Start Game")

    def get_rounds_from_input(self) -> bool:
        text = self.entry_rounds.get().strip()
        try:
            value = int(text)
            if value <= 0 or value > 50:
                raise ValueError
            self.total_rounds = value
            return True
        except ValueError:
            messagebox.showwarning("Invalid Input", "回合數請輸入 1 到 50 的整數。")
            self.entry_rounds.delete(0, tk.END)
            self.entry_rounds.insert(0, "5")
            self.total_rounds = 5
            return False

    def choose_next_word(self) -> str:
        pool = self.word_pools[self.current_difficulty]
        available = [word for word in pool if word not in self.used_words]

        if not available:
            self.used_words.clear()
            available = pool[:]

        word = random.choice(available)
        self.used_words.append(word)
        return word

    def lock_settings(self):
        self.btn_normal.config(state="disabled")
        self.btn_hard.config(state="disabled")
        self.btn_nightmare.config(state="disabled")
        self.entry_rounds.config(state="disabled")
        self.btn_start.config(state="disabled")

    def unlock_settings(self):
        self.btn_normal.config(state="normal")
        self.btn_hard.config(state="normal")
        self.btn_nightmare.config(state="normal")
        self.entry_rounds.config(state="normal")
        self.btn_start.config(state="normal")

    def update_status_labels(self):
        self.label_round.config(text=f"Round: {self.current_round}/{self.total_rounds}")
        self.label_score.config(text=f"Correct: {self.total_correct}")

    def set_result_message(self, text: str, color="#2f4858"):
        self.label_result.config(text=text, fg=color)

    def show_word_message(self, text: str):
        self.text_word.config(state="normal")
        self.text_word.delete("1.0", tk.END)
        self.text_word.insert("1.0", text)
        self.text_word.tag_add("pending", "1.0", "end-1c")
        self.text_word.config(state="disabled")

    def render_colored_word(self, typed: str):
        target = self.current_word

        self.text_word.config(state="normal")
        self.text_word.delete("1.0", tk.END)

        for i, ch in enumerate(target):
            tag = "pending"

            if i < len(typed):
                if typed[i] == ch:
                    tag = "correct"
                else:
                    tag = "wrong"

            self.text_word.insert(tk.END, ch, tag)

        self.text_word.config(state="disabled")

    def start_timer(self):
        self.cancel_timer()
        self.round_start_time = time.time()
        self.time_left = float(self.current_time_limit)
        self.update_timer()

    def update_timer(self):
        if not self.game_running or self.round_start_time is None:
            return

        elapsed = time.time() - self.round_start_time
        self.time_left = max(0.0, self.current_time_limit - elapsed)

        if self.time_left <= 3:
            self.label_time.config(fg="red")
        elif self.time_left <= 5:
            self.label_time.config(fg="#cc7a00")
        else:
            self.label_time.config(fg="#233142")

        self.label_time.config(text=f"Time: {self.time_left:.1f}s")

        if self.time_left <= 0:
            self.handle_timeout()
        else:
            self.timer_job = self.root.after(50, self.update_timer)

    def cancel_timer(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def start_game(self):
        if not self.get_rounds_from_input():
            return

        self.current_difficulty = self.difficulty_var.get()
        self.current_time_limit = self.time_limits[self.current_difficulty]

        self.game_running = True
        self.current_round = 0
        self.current_word = ""
        self.time_left = 0.0

        self.total_correct = 0
        self.total_chars = 0
        self.total_time_spent = 0.0
        self.used_words = []

        self.lock_settings()

        self.entry_input.config(state="normal", bg="white")
        self.btn_submit.config(state="normal")

        self.label_time.config(text="Time: --", fg="#233142")
        self.set_result_message("")
        self.update_status_labels()

        self.next_question()

    def next_question(self):
        if not self.game_running:
            return

        self.current_round += 1
        if self.current_round > self.total_rounds:
            self.end_game()
            return

        self.current_word = self.choose_next_word()
        self.render_colored_word("")
        self.entry_input.delete(0, tk.END)
        self.entry_input.focus_set()
        self.entry_input.config(bg="white")
        self.update_status_labels()
        self.start_timer()

    def check_answer(self, event=None):
        if not self.game_running:
            return

        self.cancel_timer()

        user_input = self.entry_input.get()
        elapsed = time.time() - self.round_start_time if self.round_start_time else 0.0
        elapsed = min(elapsed, self.current_time_limit)
        self.total_time_spent += elapsed

        if user_input == self.current_word:
            self.total_correct += 1
            self.total_chars += len(self.current_word)
            self.set_result_message("Correct!", "green")
            self.text_word.config(state="normal")
            self.text_word.delete("1.0", tk.END)
            self.text_word.insert("1.0", self.current_word, "correct")
            self.text_word.config(state="disabled")
        else:
            self.set_result_message(f"Wrong! 正確答案：{self.current_word}", "red")
            self.render_colored_word(user_input)

        self.update_status_labels()
        self.root.after(500, self.next_question)

    def handle_timeout(self):
        if not self.game_running:
            return

        self.cancel_timer()
        self.total_time_spent += self.current_time_limit
        self.set_result_message(f"Time's up! 正確答案：{self.current_word}", "#c0392b")

        self.text_word.config(state="normal")
        self.text_word.delete("1.0", tk.END)
        self.text_word.insert("1.0", self.current_word, "wrong")
        self.text_word.config(state="disabled")

        self.root.after(700, self.next_question)

    def end_game(self):
        self.game_running = False
        self.cancel_timer()

        self.entry_input.config(state="disabled", bg="#f1f1f1")
        self.btn_submit.config(state="disabled")
        self.unlock_settings()

        score_percent = (
            (self.total_correct / self.total_rounds * 100) if self.total_rounds else 0.0
        )
        wpm = (
            ((self.total_chars / 5) / (self.total_time_spent / 60))
            if self.total_time_spent > 0
            else 0.0
        )

        self.show_word_message("Game Over")
        self.label_time.config(text=f"Time: {self.total_time_spent:.1f}s", fg="#233142")

        self.label_result.config(
            text=(
                f"Final Score: {self.total_correct}/{self.total_rounds} ({score_percent:.1f}%)\n"
                f"WPM: {wpm:.1f}"
            ),
            fg="green" if score_percent >= 60 else "#c0392b",
        )

    def reset_to_idle(self):
        self.game_running = False
        self.cancel_timer()
        self.unlock_settings()

        self.current_round = 0
        self.current_word = ""
        self.time_left = 0.0

        self.entry_input.config(state="normal")
        self.entry_input.delete(0, tk.END)
        self.entry_input.config(state="disabled", bg="#f1f1f1")

        self.btn_submit.config(state="disabled")

        self.show_word_message("請先選擇難度與回合數，再按 Start Game")
        self.label_round.config(text="Round: 0/5")
        self.label_time.config(text="Time: --", fg="#233142")
        self.label_score.config(text="Correct: 0")
        self.set_result_message("")

    def update_colored_text(self, event=None):
        if not self.game_running:
            return

        typed = self.entry_input.get()
        self.render_colored_word(typed)

        if not typed:
            self.entry_input.config(bg="white")
            return

        if typed == self.current_word:
            self.entry_input.config(bg="#d4edda")
        elif self.current_word.startswith(typed):
            self.entry_input.config(bg="#fff3cd")
        else:
            self.entry_input.config(bg="#f8d7da")


if __name__ == "__main__":
    root = tk.Tk()
    app = SpeedTypingGame(root)
    root.mainloop()
