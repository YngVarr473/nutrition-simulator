# Калькулятор и симулятор питания с прогнозом

Школьный проект: **Математический симулятор «Правильное питание и набор/сброс веса»**

Есть две версии:
1. **Десктоп** — Python + CustomTkinter  
2. **Мобильный сайт** — HTML (работает на iPhone / Android)

---

## Ссылки

| Что | Ссылка |
|-----|--------|
| Репозиторий | [github.com/YngVarr473/nutrition-simulator](https://github.com/YngVarr473/nutrition-simulator) |
| Мобильный сайт (после включения Pages) | [yngvarr473.github.io/nutrition-simulator](https://yngvarr473.github.io/nutrition-simulator/) |
| Файл сайта | [index.html](https://github.com/YngVarr473/nutrition-simulator/blob/main/index.html) |

---

## Мобильная версия (сайт для телефона)

### Как запустить на iPhone / Android

#### Вариант 1 — GitHub Pages (рекомендуется)

1. Открой репозиторий: [https://github.com/YngVarr473/nutrition-simulator](https://github.com/YngVarr473/nutrition-simulator)
2. Перейди в **Settings** → слева **Pages**
3. В блоке **Build and deployment**:
   - Source: **Deploy from a branch**
   - Branch: **main**
   - Folder: **/ (root)**
4. Нажми **Save**
5. Подожди 1–2 минуты
6. Открой на телефоне:

   **https://yngvarr473.github.io/nutrition-simulator/**

#### Добавить на домашний экран (как приложение)

**iPhone (Safari):**
1. Открой сайт в Safari
2. Нажми кнопку «Поделиться» (квадрат со стрелкой)
3. Выбери **На экран «Домой»**
4. Нажми «Добавить»

**Android (Chrome):**
1. Открой сайт
2. Меню (⋮) → **Установить приложение** / **Добавить на главный экран**

После этого иконка появится на рабочем столе и будет открываться почти как обычное приложение.

#### Вариант 2 — без Pages (локально)

1. Скачай файл [index.html](https://github.com/YngVarr473/nutrition-simulator/blob/main/index.html)  
   (кнопка **Download raw file** или ZIP всего репозитория)
2. Открой файл на телефоне через приложение **Файлы**
3. Нажми «Поделиться» → **Открыть в Safari / Chrome**

---

## Десктопная версия (Python)

### Требования
- Python 3.9+
- Windows / macOS / Linux

### Установка

```bash
git clone https://github.com/YngVarr473/nutrition-simulator.git
cd nutrition-simulator
pip install -r requirements.txt
```

### Запуск

```bash
python nutrition_simulator.py
```

или

```bash
python3 nutrition_simulator.py
```

> **Windows:** если `pip` не находится — используй `python -m pip install -r requirements.txt`  
> **Linux / WSL:** может понадобиться `sudo apt install python3-tk python3-pip`

---

## Что умеет программа

- Расчёт **BMR** по формуле **Миффлина–Сан Жеора**
- Расчёт **TDEE** с учётом активности
- Целевые калории (снижение / поддержание / набор)
- Макронутриенты **КБЖУ**
- Примерное меню на день
- График прогноза веса на 2–4 недели (линейный + экспоненциальный)

---

## Математика

### BMR (Миффлин–Сан Жеор)

**Мужчины:** `10×вес + 6.25×рост − 5×возраст + 5`  
**Женщины:** `10×вес + 6.25×рост − 5×возраст − 161`

### TDEE
`TDEE = BMR × коэффициент активности` (1.2 … 1.9)

### Целевые калории
- Снижение: TDEE − 500  
- Поддержание: TDEE  
- Набор: TDEE + 400

### Прогноз веса
1 кг ≈ 7700 ккал · линейная и экспоненциальная модели

---

## Структура файлов

```
nutrition-simulator/
├── index.html               # мобильный сайт (телефон)
├── nutrition_simulator.py   # десктопное приложение
├── requirements.txt
└── README.md
```

---

## Автор

Школьный проект  
Репозиторий: [https://github.com/YngVarr473/nutrition-simulator](https://github.com/YngVarr473/nutrition-simulator)
