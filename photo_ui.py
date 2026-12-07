# -*- coding: utf-8 -*-
"""UI-mixin: tab Photo to KBJU and daily diary."""
from __future__ import annotations

from pathlib import Path
from tkinter import messagebox, filedialog
import threading
import customtkinter as ctk

from food_vision import FoodVisionAnalyzer, VisionConfig, FoodResult


class PhotoDiaryMixin:
    def _build_photo_tab(self):
        root = self.tab_photo
        root.grid_columnconfigure(0, weight=1)
        root.grid_columnconfigure(1, weight=1)

        left = ctk.CTkFrame(root, corner_radius=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(8, 4), pady=8)

        right = ctk.CTkFrame(root, corner_radius=10)
        right.grid(row=0, column=1, sticky="nsew", padx=(4, 8), pady=8)

        ctk.CTkLabel(left, text="Распознавание по фото", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=12, pady=(12, 8)
        )

        ctk.CTkLabel(left, text="Режим API:").pack(anchor="w", padx=12)
        self.vision_mode_var = ctk.StringVar(value="Онлайн (Gemini)")
        ctk.CTkOptionMenu(
            left,
            values=["Онлайн (Gemini)", "Локально (Ollama)"],
            variable=self.vision_mode_var,
            command=self._on_vision_mode_change,
        ).pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(left, text="Тип фото:").pack(anchor="w", padx=12)
        self.photo_type_var = ctk.StringVar(value="Готовое блюдо")
        type_row = ctk.CTkFrame(left, fg_color="transparent")
        type_row.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkRadioButton(type_row, text="Готовое блюдо", variable=self.photo_type_var, value="Готовое блюдо").pack(
            side="left", padx=(0, 12)
        )
        ctk.CTkRadioButton(type_row, text="Этикетка (КБЖУ)", variable=self.photo_type_var, value="Этикетка (КБЖУ)").pack(
            side="left"
        )

        ctk.CTkLabel(left, text="Base URL:").pack(anchor="w", padx=12)
        self.vision_url_entry = ctk.CTkEntry(left)
        self.vision_url_entry.pack(fill="x", padx=12, pady=(0, 6))
        self.vision_url_entry.insert(0, "http://127.0.0.1:8045/v1")

        ctk.CTkLabel(left, text="API key:").pack(anchor="w", padx=12)
        self.vision_key_entry = ctk.CTkEntry(left)
        self.vision_key_entry.pack(fill="x", padx=12, pady=(0, 6))
        self.vision_key_entry.insert(0, "123")

        ctk.CTkLabel(left, text="Модель:").pack(anchor="w", padx=12)
        self.vision_model_entry = ctk.CTkEntry(left)
        self.vision_model_entry.pack(fill="x", padx=12, pady=(0, 6))
        self.vision_model_entry.insert(0, "gemini-3.8-flash")

        self.vision_file_label = ctk.CTkLabel(left, text="Файл не выбран", text_color="#94a3b8")
        self.vision_file_label.pack(anchor="w", padx=12, pady=(4, 4))

        btn_row = ctk.CTkFrame(left, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkButton(btn_row, text="Выбрать фото", command=self._pick_vision_image, width=140).pack(
            side="left", padx=(0, 8)
        )
        self.vision_run_btn = ctk.CTkButton(btn_row, text="Распознать", command=self._run_vision_analyze)
        self.vision_run_btn.pack(side="left", fill="x", expand=True)

        self.vision_status = ctk.CTkLabel(left, text="", text_color="#94a3b8")
        self.vision_status.pack(anchor="w", padx=12, pady=(0, 8))

        ctk.CTkLabel(left, text="Результат", font=ctk.CTkFont(size=14, weight="bold")).pack(
            anchor="w", padx=12, pady=(4, 4)
        )
        self.vision_result_box = ctk.CTkTextbox(left, height=160, font=ctk.CTkFont(size=13))
        self.vision_result_box.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self.vision_result_box.insert("1.0", "Здесь появится распознанное КБЖУ…")

        self.vision_add_btn = ctk.CTkButton(
            left,
            text="Добавить в дневник / к дневному итогу",
            command=self._add_vision_to_diary,
            state="disabled",
        )
        self.vision_add_btn.pack(fill="x", padx=12, pady=(0, 12))

        ctk.CTkLabel(right, text="Дневник за сегодня", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=12, pady=(12, 8)
        )
        self.diary_summary = ctk.CTkLabel(
            right,
            text="Съедено: 0 ккал · Б 0 · Ж 0 · У 0",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.diary_summary.pack(anchor="w", padx=12, pady=(0, 4))
        self.diary_progress = ctk.CTkLabel(right, text="Цель ещё не рассчитана", text_color="#94a3b8")
        self.diary_progress.pack(anchor="w", padx=12, pady=(0, 8))

        self.diary_list = ctk.CTkTextbox(right, font=ctk.CTkFont(size=12))
        self.diary_list.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        self.diary_list.insert("1.0", "Пока пусто. Распознайте фото и нажмите «Добавить в дневник».")

        ctk.CTkButton(right, text="Очистить дневник", fg_color="#475569", command=self._clear_diary).pack(
            fill="x", padx=12, pady=(0, 12)
        )

    def _on_vision_mode_change(self, value: str):
        if "Ollama" in value or "Локально" in value:
            self.vision_url_entry.delete(0, "end")
            self.vision_url_entry.insert(0, "http://localhost:11434/v1")
            self.vision_key_entry.delete(0, "end")
            self.vision_key_entry.insert(0, "ollama")
            self.vision_model_entry.delete(0, "end")
            self.vision_model_entry.insert(0, "qwen2.5vl:7b")
        else:
            self.vision_url_entry.delete(0, "end")
            self.vision_url_entry.insert(0, "http://127.0.0.1:8045/v1")
            self.vision_key_entry.delete(0, "end")
            self.vision_key_entry.insert(0, "123")
            self.vision_model_entry.delete(0, "end")
            self.vision_model_entry.insert(0, "gemini-3.8-flash")

    def _pick_vision_image(self):
        path = filedialog.askopenfilename(
            title="Выберите фото еды или этикетки",
            filetypes=[
                ("Изображения", "*.jpg *.jpeg *.png *.webp *.JPG *.JPEG *.PNG *.WEBP"),
                ("Все файлы", "*.*"),
            ],
        )
        if not path:
            return
        self.vision_image_path = path
        self.vision_file_label.configure(text=f"Файл: {Path(path).name}")
        self.vision_status.configure(text="")

    def _current_vision_config(self) -> VisionConfig:
        mode_label = self.vision_mode_var.get()
        mode = "local" if ("Ollama" in mode_label or "Локально" in mode_label) else "online"
        return VisionConfig(
            mode=mode,
            base_url=self.vision_url_entry.get().strip()
            or ("http://localhost:11434/v1" if mode == "local" else "http://127.0.0.1:8045/v1"),
            api_key=self.vision_key_entry.get().strip() or ("ollama" if mode == "local" else "123"),
            model=self.vision_model_entry.get().strip()
            or ("qwen2.5vl:7b" if mode == "local" else "gemini-3.8-flash"),
        )

    def _run_vision_analyze(self):
        if self.vision_busy:
            return
        if not self.vision_image_path:
            messagebox.showwarning("Фото", "Сначала выберите изображение")
            return

        photo_type = "label" if "Этикетка" in self.photo_type_var.get() else "dish"
        config = self._current_vision_config()
        path = self.vision_image_path

        self.vision_busy = True
        self.vision_run_btn.configure(state="disabled", text="Распознаю…")
        self.vision_status.configure(text=f"Запрос к {config.base_url} · {config.model}")
        self.vision_add_btn.configure(state="disabled")

        def worker():
            try:
                self.analyzer.set_config(config)
                result = self.analyzer.analyze_file(path, photo_type=photo_type)
                self.after(0, lambda: self._on_vision_success(result))
            except Exception as e:
                self.after(0, lambda: self._on_vision_error(e))

        threading.Thread(target=worker, daemon=True).start()

    def _on_vision_success(self, result: FoodResult):
        self.vision_busy = False
        self.vision_run_btn.configure(state="normal", text="Распознать")
        self.last_vision_result = result
        lines = [
            f"Блюдо / продукт: {result.name}",
            f"Вес порции: {result.weight_g} г",
            f"Калории: {result.calories} ккал",
            f"Белки: {result.protein} г",
            f"Жиры: {result.fat} г",
            f"Углеводы: {result.carbs} г",
            f"Уверенность: {result.confidence}%",
        ]
        self.vision_result_box.delete("1.0", "end")
        self.vision_result_box.insert("1.0", chr(10).join(lines))
        self.vision_status.configure(text="Готово")
        self.vision_add_btn.configure(state="normal")

    def _on_vision_error(self, err: Exception):
        self.vision_busy = False
        self.vision_run_btn.configure(state="normal", text="Распознать")
        self.vision_status.configure(text="Ошибка")
        self.last_vision_result = None
        self.vision_add_btn.configure(state="disabled")
        msg = "Не удалось распознать фото." + chr(10) + chr(10)
        msg += f"{type(err).__name__}: {err}" + chr(10) + chr(10)
        msg += "Проверьте Base URL, API key, модель;" + chr(10)
        msg += "что AIStudio2API или Ollama запущены;" + chr(10)
        msg += "и что модель vision (не текстовая)."
        messagebox.showerror("Распознавание", msg)

    def _add_vision_to_diary(self):
        r = self.last_vision_result
        if not r:
            return
        self.diary_calories += r.calories
        self.diary_protein += r.protein
        self.diary_fat += r.fat
        self.diary_carbs += r.carbs
        self.diary_entries.append(r)
        self._refresh_diary_ui()
        messagebox.showinfo("Дневник", f"Добавлено: {r.name} ({r.calories} ккал)")

    def _clear_diary(self):
        self.diary_calories = 0.0
        self.diary_protein = 0.0
        self.diary_fat = 0.0
        self.diary_carbs = 0.0
        self.diary_entries = []
        self._refresh_diary_ui()

    def _refresh_diary_ui(self):
        self.diary_summary.configure(
            text=(
                f"Съедено: {self.diary_calories:.0f} ккал · "
                f"Б {self.diary_protein:.0f} · Ж {self.diary_fat:.0f} · У {self.diary_carbs:.0f}"
            )
        )
        if self.target_calories > 0:
            left = self.target_calories - self.diary_calories
            self.diary_progress.configure(
                text=f"Цель: {self.target_calories:.0f} ккал · осталось {left:.0f} ккал"
            )
        else:
            self.diary_progress.configure(
                text="Сначала нажмите «Рассчитать» слева — появится цель ккал"
            )

        self.diary_list.delete("1.0", "end")
        if not self.diary_entries:
            self.diary_list.insert(
                "1.0", "Пока пусто. Распознайте фото и нажмите «Добавить в дневник»."
            )
            return
        lines = []
        for i, e in enumerate(self.diary_entries, 1):
            lines.append(
                f"{i}. {e.name} — {e.calories} ккал "
                f"(Б {e.protein} / Ж {e.fat} / У {e.carbs}), {e.weight_g} г"
            )
        self.diary_list.insert("1.0", chr(10).join(lines))
