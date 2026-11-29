import math
import tkinter as tk
from tkinter import messagebox

# -----------------------------
# Критерії та ваги моделі
# -----------------------------

WEIGHTS = [25, 20, 20, 20, 15]

QUESTIONS = [
    "Як часто ти публікуєш інформацію про особисте життя?",
    "Як часто публікуєш подробиці свого повсякденного життя?",
    "Наскільки відкриті твої профілі для незнайох користувачів?",
    "Чи доступні твої публікації людям, яких ти не знаєш?",
    "Як часто перевіряєш налаштування приватності?",
    "Чи перевіряєш дозволи мобільних застосунків?",
    "Чи використовуєш однакові дані профілю на різних платформах?",
    "Чи враховуєш, що дані з різних публікацій можуть доповнювати одне одного?",
    "Чи переглядаєш старі публікації?",
    "Чи розумієш, що інформація може залишитися доступною після видалення?"
]

# -----------------------------
# Створення вікна
# -----------------------------

root = tk.Tk()
root.title("Digital Footprint Check")
root.geometry("720x650")
root.configure(bg="#EAF2F8")

title = tk.Label(
    root,
    text="КАЛЬКУЛЯТОР ЦИФРОВОГО РИЗИКУ",
    font=("Arial", 14, "bold"),
    bg="#EAF2F8",
    fg="#173B67"
)
title.pack(pady=(10, 2))

subtitle = tk.Label(
    root,
    text="Оціни свої цифрові звички (0 — ніколи/ні, 4 — завжди/так)",
    font=("Arial", 10),
    bg="#EAF2F8"
)
subtitle.pack(pady=(0, 8))

# -----------------------------
# Загальний блок із прокруткою (Питання + Результат)
# -----------------------------

container = tk.Frame(root, bg="#EAF2F8")
container.pack(fill="both", expand=True, padx=15, pady=5)

canvas = tk.Canvas(container, bg="#EAF2F8", highlightthickness=0)
scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)

scrollable_frame = tk.Frame(canvas, bg="#EAF2F8")

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

def on_canvas_configure(event):
    canvas.itemconfig(canvas_window, width=event.width)

canvas.bind("<Configure>", on_canvas_configure)
canvas.configure(yscrollcommand=scrollbar.set)

def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

canvas.bind_all("<MouseWheel>", on_mousewheel)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# -----------------------------
# Додавання запитань у scrollable_frame
# -----------------------------

answers = []

for i, question in enumerate(QUESTIONS):
    block = tk.Frame(scrollable_frame, bg="white", bd=1, relief="solid")
    block.pack(fill="x", pady=4, padx=2)

    label = tk.Label(
        block,
        text=f"{i + 1}. {question}",
        font=("Arial", 10, "bold"),
        bg="white",
        wraplength=620,
        justify="left"
    )
    label.pack(anchor="w", padx=10, pady=(6, 2))

    var = tk.IntVar(value=-1)
    answers.append(var)

    options = tk.Frame(block, bg="white")
    options.pack(anchor="w", padx=10, pady=(2, 6))

    for score in range(5):
        rb = tk.Radiobutton(
            options,
            text=str(score),
            variable=var,
            value=score,
            bg="white",
            font=("Arial", 10)
        )
        rb.pack(side="left", padx=8)

# -----------------------------
# Блок результатів та індикаторів (усередині прокрутки)
# -----------------------------

result_card = tk.Frame(scrollable_frame, bg="white", bd=1, relief="solid")
result_card.pack(fill="x", pady=(12, 10), padx=2)

indicators_frame = tk.Frame(result_card, bg="white")
indicators_frame.pack(pady=(10, 5))

# 1. Лінійний індикатор
risk_canvas = tk.Canvas(
    indicators_frame,
    width=460,
    height=65,
    bg="white",
    highlightthickness=0
)
risk_canvas.pack(side="left", padx=5)

risk_canvas.create_rectangle(
    10, 25, 450, 50,
    fill="#D5DFEA",
    outline=""
)

risk_bar = risk_canvas.create_rectangle(
    10, 25, 10, 50,
    fill="#5BAE78",
    outline=""
)

risk_text = risk_canvas.create_text(
    230, 12,
    text="0 / 100",
    font=("Arial", 10, "bold"),
    fill="#173B67"
)

# 2. Напівкруглий індикатор (спідометр)
gauge_canvas = tk.Canvas(
    indicators_frame,
    width=150,
    height=90,
    bg="white",
    highlightthickness=0
)
gauge_canvas.pack(side="left", padx=10)

gauge_canvas.create_arc(15, 10, 135, 130, start=135, extent=45, style="arc", width=13, outline="#5BAE78")
gauge_canvas.create_arc(15, 10, 135, 130, start=90, extent=45, style="arc", width=13, outline="#E7BE49")
gauge_canvas.create_arc(15, 10, 135, 130, start=45, extent=45, style="arc", width=13, outline="#E68A48")
gauge_canvas.create_arc(15, 10, 135, 130, start=0, extent=45, style="arc", width=13, outline="#D95B5B")

gauge_needle = gauge_canvas.create_line(75, 70, 25, 70, width=3, fill="#173B67", arrow=tk.LAST)
gauge_canvas.create_oval(69, 64, 81, 76, fill="#173B67", outline="")
gauge_value_text = gauge_canvas.create_text(75, 83, text="0%", font=("Arial", 9, "bold"), fill="#173B67")

# Текст рекомендацій
result_label = tk.Label(
    result_card,
    text="Натисніть «РОЗРАХУВАТИ РИЗИК», щоб побачити результат та рекомендації.",
    font=("Arial", 10),
    bg="white",
    fg="#173B67",
    wraplength=620,
    justify="left"
)
result_label.pack(pady=(5, 12), padx=15, anchor="w")

# -----------------------------
# Розрахунок ризику
# -----------------------------

def calculate_risk():
    if any(var.get() == -1 for var in answers):
        messagebox.showwarning(
            "Увага",
            "Будь ласка, дайте відповідь на всі запитання."
        )
        return

    scores = [var.get() for var in answers]

    criteria = [
        (scores[0] + scores[1]) / 2,
        (scores[2] + scores[3]) / 2,
        (scores[4] + scores[5]) / 2,
        (scores[6] + scores[7]) / 2,
        (scores[8] + scores[9]) / 2
    ]

    risk = sum(
        score * weight
        for score, weight in zip(criteria, WEIGHTS)
    ) / 4

    risk = round(risk, 1)

    if risk < 25:
        level = "НИЗЬКИЙ"
    elif risk < 50:
        level = "ПОМІРНИЙ"
    elif risk < 75:
        level = "ПІДВИЩЕНИЙ"
    else:
        level = "ВИСОКИЙ"

    recommendations = []

    if criteria[0] >= 2:
        recommendations.append("Обмежуй публікацію подробиць особистого життя.")
    if criteria[1] >= 2:
        recommendations.append("Переглянь доступність профілів та публікацій.")
    if criteria[2] >= 2:
        recommendations.append("Перевір налаштування приватності та дозволи застосунків.")
    if criteria[3] >= 2:
        recommendations.append("Уникай повторення однакових даних у різних профілях.")
    if criteria[4] >= 2:
        recommendations.append("Регулярно переглядай старі публікації та цифровий слід.")

    if not recommendations:
        recommendations.append("Продовжуй дотримуватися правил цифрової приватності.")

    result_text = (
        f"Індекс цифрового ризику: {risk}/100 ({level})\n\n"
        "Рекомендації:\n"
        + "\n".join(f"• {item}" for item in recommendations)
    )

    result_label.config(text=result_text)
    update_risk_indicator(risk)
    update_gauge_indicator(risk)

    # Оновлюємо геометрію та автоматично прокручуємо вниз до результатів
    root.update_idletasks()
    canvas.yview_moveto(1.0)

def update_risk_indicator(risk):
    if risk < 25:
        color = "#5BAE78"
        level = "НИЗЬКИЙ"
    elif risk < 50:
        color = "#E7BE49"
        level = "ПОМІРНИЙ"
    elif risk < 75:
        color = "#E68A48"
        level = "ПІДВИЩЕНИЙ"
    else:
        color = "#D95B5B"
        level = "ВИСОКИЙ"

    bar_width = 440
    current_width = bar_width * risk / 100

    risk_canvas.coords(risk_bar, 10, 25, 10 + current_width, 50)
    risk_canvas.itemconfig(risk_bar, fill=color)
    risk_canvas.itemconfig(risk_text, text=f"{risk} / 100 — {level}")

def update_gauge_indicator(risk):
    angle = math.radians(180 - (risk * 1.8))
    cx, cy = 75, 70
    length = 45

    nx = cx + length * math.cos(angle)
    ny = cy - length * math.sin(angle)

    gauge_canvas.coords(gauge_needle, cx, cy, nx, ny)
    gauge_canvas.itemconfig(gauge_value_text, text=f"{risk}%")

# -----------------------------
# Фіксована кнопка внизу вікна
# -----------------------------

bottom_frame = tk.Frame(root, bg="#EAF2F8")
bottom_frame.pack(fill="x", padx=15, pady=8)

button = tk.Button(
    bottom_frame,
    text="РОЗРАХУВАТИ РИЗИК",
    command=calculate_risk,
    font=("Arial", 11, "bold"),
    bg="#21618C",
    fg="white",
    padx=25,
    pady=8,
    cursor="hand2"
)
button.pack()

root.mainloop()
