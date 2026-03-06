import tkinter as tk
import random

root = tk.Tk()
root.title("Speed Typing Challenge")
root.geometry("480x440")

words_normal = ["apple", "banana", "window", "python", "keyboard"]
words_hard = ["algorithm", "database", "middleware", "javascript", "processor"]
words_nightmare = [
    "synchronization",
    "characteristic",
    "infrastructure",
    "virtualization",
    "responsibility",
]

word_pools = {"Normal": words_normal, "Hard": words_hard, "Nightmare": words_nightmare}

time_limits = {"Normal": 10.0, "Hard": 7.0, "Nightmare": 5.0}

total_rounds = 5
current_round = 0
current_word = ""
game_running = False

time_left = 0.0
timer_id = None
current_difficulty = "Normal"
current_time_limit = 0.0

total_correct = 0
total_chars = 0
total_time_spent = 0.0

difficulty_var = tk.StringVar(value="Normal")

frame_difficulty = tk.Frame(root)
frame_difficulty.pack(pady=5)

label_diff = tk.Label(frame_difficulty, text="Difficulty:", font=("Arial", 12))
label_diff.pack(side=tk.LEFT, padx=5)

btn_normal = tk.Radiobutton(
    frame_difficulty, text="Normal", variable=difficulty_var, value="Normal"
)
btn_normal.pack(side=tk.LEFT)

btn_hard = tk.Radiobutton(
    frame_difficulty, text="Hard", variable=difficulty_var, value="Hard"
)
btn_hard.pack(side=tk.LEFT)

btn_nightmare = tk.Radiobutton(
    frame_difficulty, text="Nightmare", variable=difficulty_var, value="Nightmare"
)
btn_nightmare.pack(side=tk.LEFT)

frame_rounds = tk.Frame(root)
frame_rounds.pack(pady=10)

label_set_rounds = tk.Label(frame_rounds, text="Rounds:", font=("Arial", 12))
label_set_rounds.pack(side=tk.LEFT)

entry_rounds = tk.Entry(frame_rounds, width=5, font=("Arial", 12))
entry_rounds.pack(side=tk.LEFT, padx=5)
entry_rounds.insert(0, "5")

label_round = tk.Label(root, text="Round: 0/5", font=("Arial", 12))
label_round.pack(pady=5)

label_time = tk.Label(root, text="Time: 0.0s", font=("Arial", 12))
label_time.pack(pady=5)

label_word = tk.Label(root, text="請選擇難度與回合後按 Start", font=("Arial", 20))
label_word.pack(pady=20)

entry_input = tk.Entry(root, font=("Arial", 16))
entry_input.pack(pady=10)

label_result = tk.Label(root, text="", font=("Arial", 14))
label_result.pack(pady=10)


def get_rounds_from_input():
    global total_rounds

    text = entry_rounds.get()
    try:
        value = int(text)
        if value <= 0:
            raise ValueError
        total_rounds = value
    except:
        total_rounds = 5
        entry_rounds.delete(0, tk.END)
        entry_rounds.insert(0, "5")


def start_timer():
    global time_left, timer_id, current_time_limit

    if timer_id is not None:
        root.after_cancel(timer_id)

    current_time_limit = time_limits[current_difficulty]
    time_left = current_time_limit

    label_time.config(text=f"Time: {time_left:.1f}s")
    timer_id = root.after(100, countdown)


def countdown():
    global time_left, timer_id, game_running, total_time_spent

    if not game_running:
        return

    time_left -= 0.1

    if time_left <= 0:
        time_left = 0.0
        label_time.config(text=f"Time: {time_left:.1f}s")

        total_time_spent += current_time_limit

        label_result.config(text=f"Time's up! ({current_word})")
        timer_id = None
        next_question()
    else:
        label_time.config(text=f"Time: {time_left:.1f}s")
        timer_id = root.after(100, countdown)


def next_question():
    global current_word, current_round, game_running

    if not game_running:
        return

    current_round += 1

    if current_round > total_rounds:
        end_game()
        return

    label_round.config(text=f"Round: {current_round}/{total_rounds}")

    pool = word_pools[current_difficulty]
    current_word = random.choice(pool)
    label_word.config(text=current_word)

    entry_input.delete(0, tk.END)
    entry_input.focus()

    start_timer()


def start_game():
    global current_round, game_running, current_difficulty
    global total_correct, total_chars, total_time_spent

    get_rounds_from_input()
    current_difficulty = difficulty_var.get()

    game_running = True
    current_round = 0

    total_correct = 0
    total_chars = 0
    total_time_spent = 0.0

    label_result.config(text="")
    label_word.config(text="")
    label_round.config(text=f"Round: 0/{total_rounds}")
    label_time.config(text="Time: 0.0s")

    btn_normal.config(state="disabled")
    btn_hard.config(state="disabled")
    btn_nightmare.config(state="disabled")

    next_question()


def check_answer(event=None):
    global timer_id, total_correct, total_chars, total_time_spent

    if not game_running:
        return

    if timer_id is not None:
        root.after_cancel(timer_id)
        timer_id = None

    user_input = entry_input.get()

    elapsed = current_time_limit - time_left
    if elapsed < 0:
        elapsed = 0
    total_time_spent += elapsed

    if user_input == current_word:
        label_result.config(text="Correct!")
        total_correct += 1
        total_chars += len(current_word)
    else:
        label_result.config(text=f"Wrong! ({current_word})")

    next_question()


def end_game():
    global game_running, timer_id

    game_running = False

    if timer_id is not None:
        root.after_cancel(timer_id)
        timer_id = None

    label_word.config(text="Game Over")

    if total_rounds > 0:
        score_percent = (total_correct / total_rounds) * 100
    else:
        score_percent = 0.0

    if total_time_spent > 0:
        wpm = (total_chars / 5) / (total_time_spent / 60)
    else:
        wpm = 0.0

    label_result.config(
        text=f"Score: {total_correct}/{total_rounds} ({score_percent:.1f}%)\nWPM: {wpm:.1f}"
    )

    btn_normal.config(state="normal")
    btn_hard.config(state="normal")
    btn_nightmare.config(state="normal")


btn_start = tk.Button(root, text="Start", font=("Arial", 14), command=start_game)
btn_start.pack(pady=20)

entry_input.bind("<Return>", check_answer)

root.mainloop()
