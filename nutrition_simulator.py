#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Калькулятор и симулятор питания с прогнозом
Школьный проект: Математический симулятор «Правильное питание и набор/сброс веса»

Формулы:
- BMR: Миффлин–Сан Жеор
- TDEE: BMR × коэффициент активности
- Макронутриенты: процентное распределение по цели
- Прогноз веса: линейный и экспоненциальный модели
"""

import customtkinter as ctk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from datetime import datetime, timedelta

# Тема
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class NutritionSimulator(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Калькулятор и симулятор питания с прогнозом")
        self.geometry("1100x750")
        self.minsize(1000, 700)

        # Данные
        self.bmr = 0.0
        self.tdee = 0.0
        self.target_calories = 0.0
        self.protein_g = 0.0
        self.fat_g = 0.0
        self.carbs_g = 0.0

        self.create_widgets()

    def create_widgets(self):
        # ========== Левая панель — ввод ==========
        left = ctk.CTkFrame(self, width=340, corner_radius=12)
        left.pack(side="left", fill="y", padx=12, pady=12)
        left.pack_propagate(False)

        ctk.CTkLabel(
            left, text="Данные пользователя",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(18, 12))

        # Пол
        ctk.CTkLabel(left, text="Пол:").pack(anchor="w", padx=20)
        self.gender_var = ctk.StringVar(value="Мужской")
        gender_frame = ctk.CTkFrame(left, fg_color="transparent")
        gender_frame.pack(fill="x", padx=20, pady=(0, 10))
        ctk.CTkRadioButton(gender_frame, text="Мужской", variable=self.gender_var, value="Мужской").pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(gender_frame, text="Женский", variable=self.gender_var, value="Женский").pack(side="left")

        # Возраст
        ctk.CTkLabel(left, text="Возраст (лет):").pack(anchor="w", padx=20)
        self.age_entry = ctk.CTkEntry(left, placeholder_text="например 17")
        self.age_entry.pack(fill="x", padx=20, pady=(0, 10))
        self.age_entry.insert(0, "17")

        # Рост
        ctk.CTkLabel(left, text="Рост (см):").pack(anchor="w", padx=20)
        self.height_entry = ctk.CTkEntry(left, placeholder_text="например 175")
        self.height_entry.pack(fill="x", padx=20, pady=(0, 10))
        self.height_entry.insert(0, "175")

        # Вес
        ctk.CTkLabel(left, text="Вес (кг):").pack(anchor="w", padx=20)
        self.weight_entry = ctk.CTkEntry(left, placeholder_text="например 70")
        self.weight_entry.pack(fill="x", padx=20, pady=(0, 10))
        self.weight_entry.insert(0, "70")

        # Активность
        ctk.CTkLabel(left, text="Уровень активности:").pack(anchor="w", padx=20)
        self.activity_var = ctk.StringVar(value="Умеренная")
        self.activity_menu = ctk.CTkOptionMenu(
            left,
            values=[
                "Сидячий образ жизни",
                "Лёгкая активность",
                "Умеренная",
                "Высокая",
                "Очень высокая"
            ],
            variable=self.activity_var
        )
        self.activity_menu.pack(fill="x", padx=20, pady=(0, 10))

        # Цель
        ctk.CTkLabel(left, text="Цель:").pack(anchor="w", padx=20)
        self.goal_var = ctk.StringVar(value="Поддержание")
        self.goal_menu = ctk.CTkOptionMenu(
            left,
            values=["Снижение веса", "Поддержание", "Набор веса"],
            variable=self.goal_var
        )
        self.goal_menu.pack(fill="x", padx=20, pady=(0, 15))

        # Кнопка расчёта
        self.calc_btn = ctk.CTkButton(
            left, text="Рассчитать",
            command=self.calculate,
            height=40,
            font=ctk.CTkFont(size=15, weight="bold")
        )
        self.calc_btn.pack(fill="x", padx=20, pady=(5, 15))

        # Результаты BMR / TDEE
        self.result_frame = ctk.CTkFrame(left, corner_radius=10)
        self.result_frame.pack(fill="x", padx=15, pady=(0, 10))

        self.bmr_label = ctk.CTkLabel(self.result_frame, text="BMR: — ккал", font=ctk.CTkFont(size=14))
        self.bmr_label.pack(pady=(10, 2))
        self.tdee_label = ctk.CTkLabel(self.result_frame, text="TDEE: — ккал", font=ctk.CTkFont(size=14))
        self.tdee_label.pack(pady=2)
        self.target_label = ctk.CTkLabel(
            self.result_frame, text="Целевые калории: — ккал",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.target_label.pack(pady=(2, 10))

        # Макросы
        self.macro_frame = ctk.CTkFrame(left, corner_radius=10)
        self.macro_frame.pack(fill="x", padx=15, pady=(0, 15))

        ctk.CTkLabel(self.macro_frame, text="Макронутриенты (КБЖУ)", font=ctk.CTkFont(size=13, weight="bold")).pack(pady=(8, 4))
        self.protein_label = ctk.CTkLabel(self.macro_frame, text="Белки: — г")
        self.protein_label.pack()
        self.fat_label = ctk.CTkLabel(self.macro_frame, text="Жиры: — г")
        self.fat_label.pack()
        self.carbs_label = ctk.CTkLabel(self.macro_frame, text="Углеводы: — г")
        self.carbs_label.pack(pady=(0, 8))

        # ========== Правая панель ==========
        right = ctk.CTkFrame(self, corner_radius=12)
        right.pack(side="right", fill="both", expand=True, padx=(0, 12), pady=12)

        # Вкладки
        self.tabview = ctk.CTkTabview(right, corner_radius=10)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_menu = self.tabview.add("Меню на день")
        self.tab_forecast = self.tabview.add("Прогноз веса")
        self.tab_info = self.tabview.add("О формулах")

        # --- Вкладка Меню ---
        self.menu_text = ctk.CTkTextbox(self.tab_menu, font=ctk.CTkFont(size=13), wrap="word")
        self.menu_text.pack(fill="both", expand=True, padx=8, pady=8)
        self.menu_text.insert("1.0", "Нажмите «Рассчитать», чтобы получить рекомендации по меню.")

        # --- Вкладка Прогноз ---
        forecast_controls = ctk.CTkFrame(self.tab_forecast, fg_color="transparent")
        forecast_controls.pack(fill="x", padx=8, pady=(8, 4))

        ctk.CTkLabel(forecast_controls, text="Срок прогноза:").pack(side="left", padx=(0, 8))
        self.weeks_var = ctk.StringVar(value="4 недели")
        ctk.CTkOptionMenu(
            forecast_controls,
            values=["2 недели", "3 недели", "4 недели"],
            variable=self.weeks_var,
            width=120,
            command=lambda _: self.plot_forecast()
        ).pack(side="left")

        self.canvas_frame = ctk.CTkFrame(self.tab_forecast)
        self.canvas_frame.pack(fill="both", expand=True, padx=8, pady=8)

        self.fig = Figure(figsize=(7, 4), dpi=100, facecolor="#2b2b2b")
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.canvas_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # --- Вкладка О формулах ---
        info_text = ctk.CTkTextbox(self.tab_info, font=ctk.CTkFont(size=13), wrap="word")
        info_text.pack(fill="both", expand=True, padx=8, pady=8)
        info_text.insert("1.0", self.get_formulas_text())
        info_text.configure(state="disabled")

    def get_formulas_text(self):
        return """МАТЕМАТИЧЕСКАЯ ОСНОВА ПРОЕКТА

1. Базовый метаболизм (BMR) — формула Миффлина–Сан Жеора (1990)

   Для мужчин:
   BMR = 10 × вес(кг) + 6.25 × рост(см) − 5 × возраст(лет) + 5

   Для женщин:
   BMR = 10 × вес(кг) + 6.25 × рост(см) − 5 × возраст(лет) − 161

2. Общий расход энергии (TDEE)

   TDEE = BMR × коэффициент активности

   Коэффициенты:
   • Сидячий образ жизни ........ 1.2
   • Лёгкая активность ........... 1.375
   • Умеренная ................... 1.55
   • Высокая ..................... 1.725
   • Очень высокая ............... 1.9

3. Целевые калории

   • Снижение веса:  TDEE − 500 ккал (дефицит ≈ 0.5 кг/нед)
   • Поддержание:    TDEE
   • Набор веса:     TDEE + 400 ккал

4. Распределение макронутриентов (КБЖУ)

   Белки  = 4 ккал/г
   Жиры   = 9 ккал/г
   Углеводы = 4 ккал/г

   При снижении:   белки 30%, жиры 25%, углеводы 45%
   При поддержании: белки 25%, жиры 30%, углеводы 45%
   При наборе:     белки 25%, жиры 25%, углеводы 50%

5. Прогноз изменения веса

   Линейная модель:
   Δвес = (целевые_калории − TDEE) × дни / 7700
   (1 кг жира ≈ 7700 ккал)

   Экспоненциальная модель (учёт адаптации):
   вес(t) = вес₀ × e^(k·t) + целевой_вес × (1 − e^(k·t))
   где k — коэффициент скорости изменения.

Проект демонстрирует применение математических моделей
в реальной жизненной задаче — управлении весом."""

    def get_activity_multiplier(self):
        mapping = {
            "Сидячий образ жизни": 1.2,
            "Лёгкая активность": 1.375,
            "Умеренная": 1.55,
            "Высокая": 1.725,
            "Очень высокая": 1.9
        }
        return mapping.get(self.activity_var.get(), 1.55)

    def calculate_bmr(self, weight, height, age, gender):
        """Формула Миффлина–Сан Жеора"""
        if gender == "Мужской":
            return 10 * weight + 6.25 * height - 5 * age + 5
        else:
            return 10 * weight + 6.25 * height - 5 * age - 161

    def get_macros(self, calories, goal):
        """Процентное распределение макронутриентов"""
        if goal == "Снижение веса":
            p_ratio, f_ratio, c_ratio = 0.30, 0.25, 0.45
        elif goal == "Набор веса":
            p_ratio, f_ratio, c_ratio = 0.25, 0.25, 0.50
        else:  # Поддержание
            p_ratio, f_ratio, c_ratio = 0.25, 0.30, 0.45

        protein = (calories * p_ratio) / 4
        fat = (calories * f_ratio) / 9
        carbs = (calories * c_ratio) / 4
        return protein, fat, carbs

    def generate_menu(self, calories, protein, fat, carbs, goal):
        """Простое меню на день с учётом КБЖУ"""
        meals = {
            "Снижение веса": [
                ("Завтрак", "Овсянка на воде 60 г + яйцо + ягоды", 320, 18, 8, 40),
                ("Перекус", "Греческий йогурт 150 г + яблоко", 180, 15, 4, 20),
                ("Обед", "Куриная грудка 150 г + гречка 70 г + овощи", 420, 42, 8, 45),
                ("Перекус", "Творог 5% 150 г", 160, 27, 5, 5),
                ("Ужин", "Рыба (треска) 150 г + салат + овощи", 280, 35, 6, 15),
            ],
            "Поддержание": [
                ("Завтрак", "Омлет из 2 яиц + тост цельнозерновой + авокадо", 450, 22, 28, 25),
                ("Перекус", "Банан + горсть орехов (30 г)", 280, 6, 16, 30),
                ("Обед", "Индейка 150 г + рис 80 г + овощи + масло", 520, 40, 14, 55),
                ("Перекус", "Творог 150 г + мёд", 220, 25, 5, 18),
                ("Ужин", "Лосось 120 г + киноа 60 г + салат", 480, 35, 22, 35),
            ],
            "Набор веса": [
                ("Завтрак", "Овсянка на молоке 80 г + банан + арахисовая паста 20 г + яйцо", 580, 25, 22, 70),
                ("Перекус", "Протеиновый коктейль + банан", 350, 30, 6, 40),
                ("Обед", "Говядина 180 г + картофель 200 г + овощи", 650, 48, 18, 60),
                ("Перекус", "Творог 200 г + орехи 30 г + мёд", 420, 35, 20, 25),
                ("Ужин", "Курица 180 г + паста 100 г + сыр + овощи", 620, 50, 18, 55),
            ]
        }

        base = meals.get(goal, meals["Поддержание"])
        total_cal = sum(m[2] for m in base)
        total_p = sum(m[3] for m in base)
        total_f = sum(m[4] for m in base)
        total_c = sum(m[5] for m in base)

        # Масштабируем под целевые калории
        scale = calories / total_cal if total_cal > 0 else 1.0

        lines = []
        lines.append(f"Рекомендуемое меню на день (цель: {goal})")
        lines.append("=" * 55)
        lines.append("")

        scaled_cal = scaled_p = scaled_f = scaled_c = 0
        for name, desc, cal, p, f, c in base:
            sc, sp, sf, scarb = cal * scale, p * scale, f * scale, c * scale
            scaled_cal += sc
            scaled_p += sp
            scaled_f += sf
            scaled_c += scarb
            lines.append(f"▸ {name}")
            lines.append(f"  {desc}")
            lines.append(f"  ≈ {sc:.0f} ккал | Б {sp:.0f} г | Ж {sf:.0f} г | У {scarb:.0f} г")
            lines.append("")

        lines.append("-" * 55)
        lines.append(f"ИТОГО: {scaled_cal:.0f} ккал")
        lines.append(f"Белки: {scaled_p:.0f} г  |  Жиры: {scaled_f:.0f} г  |  Углеводы: {scaled_c:.0f} г")
        lines.append("")
        lines.append("Примечание: меню приблизительное. Реальные продукты")
        lines.append("можно заменять на аналогичные по КБЖУ.")
        return "\n".join(lines)

    def calculate(self):
        try:
            age = int(self.age_entry.get())
            height = float(self.height_entry.get())
            weight = float(self.weight_entry.get())
            gender = self.gender_var.get()
            goal = self.goal_var.get()

            if age < 10 or age > 100:
                raise ValueError("Возраст должен быть от 10 до 100 лет")
            if height < 100 or height > 250:
                raise ValueError("Рост должен быть от 100 до 250 см")
            if weight < 30 or weight > 300:
                raise ValueError("Вес должен быть от 30 до 300 кг")

        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e) if "должен" in str(e) else "Проверьте правильность введённых данных")
            return

        # Расчёты
        self.bmr = self.calculate_bmr(weight, height, age, gender)
        multiplier = self.get_activity_multiplier()
        self.tdee = self.bmr * multiplier

        if goal == "Снижение веса":
            self.target_calories = self.tdee - 500
        elif goal == "Набор веса":
            self.target_calories = self.tdee + 400
        else:
            self.target_calories = self.tdee

        # Не даём калориям упасть слишком низко
        min_cal = 1200 if gender == "Женский" else 1500
        self.target_calories = max(self.target_calories, min_cal)

        self.protein_g, self.fat_g, self.carbs_g = self.get_macros(self.target_calories, goal)

        # Обновляем интерфейс
        self.bmr_label.configure(text=f"BMR: {self.bmr:.0f} ккал")
        self.tdee_label.configure(text=f"TDEE: {self.tdee:.0f} ккал")
        self.target_label.configure(text=f"Целевые калории: {self.target_calories:.0f} ккал")

        self.protein_label.configure(text=f"Белки: {self.protein_g:.0f} г  ({self.protein_g*4/self.target_calories*100:.0f}%)")
        self.fat_label.configure(text=f"Жиры: {self.fat_g:.0f} г  ({self.fat_g*9/self.target_calories*100:.0f}%)")
        self.carbs_label.configure(text=f"Углеводы: {self.carbs_g:.0f} г  ({self.carbs_g*4/self.target_calories*100:.0f}%)")

        # Меню
        menu = self.generate_menu(self.target_calories, self.protein_g, self.fat_g, self.carbs_g, goal)
        self.menu_text.delete("1.0", "end")
        self.menu_text.insert("1.0", menu)

        # График
        self.current_weight = weight
        self.plot_forecast()

    def plot_forecast(self):
        if not hasattr(self, "current_weight") or self.tdee == 0:
            return

        weeks_str = self.weeks_var.get()
        weeks = int(weeks_str.split()[0])
        days = weeks * 7

        # Калорийный баланс в день
        daily_diff = self.target_calories - self.tdee  # отрицательный при дефиците

        # Линейная модель: 7700 ккал ≈ 1 кг
        daily_weight_change = daily_diff / 7700.0

        t = np.arange(0, days + 1)
        linear_weight = self.current_weight + daily_weight_change * t

        # Экспоненциальная модель (простая адаптация)
        if abs(daily_weight_change) > 1e-6:
            W0 = self.current_weight
            asymptotic_change = daily_weight_change / 0.02
            exp_weight = W0 + asymptotic_change * (1 - np.exp(-0.02 * t))
        else:
            exp_weight = np.full_like(t, self.current_weight, dtype=float)

        # График
        self.ax.clear()
        self.ax.set_facecolor("#1e1e1e")
        self.fig.patch.set_facecolor("#2b2b2b")

        self.ax.plot(t, linear_weight, label="Линейный прогноз", color="#3b8ed0", linewidth=2.2)
        self.ax.plot(t, exp_weight, label="Экспоненциальный прогноз", color="#e67e22", linewidth=2.2, linestyle="--")
        self.ax.axhline(self.current_weight, color="#888888", linestyle=":", alpha=0.7, label="Текущий вес")

        self.ax.set_xlabel("Дни", color="white")
        self.ax.set_ylabel("Вес, кг", color="white")
        self.ax.set_title(f"Прогноз изменения веса на {weeks} нед.", color="white", fontsize=12)
        self.ax.tick_params(colors="white")
        self.ax.legend(facecolor="#2b2b2b", edgecolor="#555", labelcolor="white")
        self.ax.grid(True, alpha=0.25, color="gray")

        for spine in self.ax.spines.values():
            spine.set_color("#555555")

        self.fig.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    app = NutritionSimulator()
    app.mainloop()
