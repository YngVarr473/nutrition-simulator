# Распознавание еды по фото

## Установка

```bash
pip install -r requirements.txt
```

## Режимы

### 1. Онлайн (Gemini через AIStudio2API)

1. Запусти свой OpenAI-совместимый proxy (AIStudio2API и т.п.)
2. В приложении: вкладка **Фото → КБЖУ**
3. Режим: **Онлайн (Gemini)**
4. По умолчанию:
   - Base URL: `http://127.0.0.1:8045/v1`
   - API key: `123`
   - Model: `gemini-3.8-flash`
5. Подставь свой URL/ключ/модель при необходимости

### 2. Локально (Ollama Vision)

```bash
ollama pull qwen2.5vl:7b
ollama serve
```

В приложении:
- Режим: **Локально (Ollama)**
- Base URL: `http://localhost:11434/v1`
- API key: `ollama`
- Model: `qwen2.5vl:7b` (или другая vision-модель)

> Текстовый `deepseek-r1` картинки **не** читает — нужна VL/vision модель.

## CLI

```bash
python food_vision.py photo.jpg --mode local --type dish
python food_vision.py label.png --mode online --type label --base-url http://127.0.0.1:8045/v1 --api-key 123
```

## JSON ответ

```json
{"name": "str", "weight_g": 0, "calories": 0, "protein": 0, "fat": 0, "carbs": 0, "confidence": 0}
```
