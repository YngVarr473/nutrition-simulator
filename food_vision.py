#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль распознавания еды и этикеток по фото.
OpenAI-совместимый API: онлайн (Gemini proxy) или локально (Ollama Vision).
"""

from __future__ import annotations

import base64
import json
import mimetypes
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Optional

try:
    from openai import OpenAI
except ImportError as e:  # pragma: no cover
    raise ImportError(
        "Нужен пакет openai: pip install openai"
    ) from e


PhotoType = Literal["dish", "label"]
BackendMode = Literal["online", "local"]


@dataclass
class VisionConfig:
    mode: BackendMode = "online"
    base_url: str = "http://127.0.0.1:8045/v1"
    api_key: str = "123"
    model: str = "gemini-3.8-flash"
    timeout: float = 120.0

    @classmethod
    def online(
        cls,
        base_url: str = "http://127.0.0.1:8045/v1",
        api_key: str = "123",
        model: str = "gemini-3.8-flash",
    ) -> "VisionConfig":
        return cls(mode="online", base_url=base_url, api_key=api_key, model=model)

    @classmethod
    def local(
        cls,
        base_url: str = "http://localhost:11434/v1",
        api_key: str = "ollama",
        model: str = "qwen2.5vl:7b",
    ) -> "VisionConfig":
        return cls(mode="local", base_url=base_url, api_key=api_key, model=model)


@dataclass
class FoodResult:
    name: str = "Неизвестно"
    weight_g: int = 0
    calories: int = 0
    protein: float = 0.0
    fat: float = 0.0
    carbs: float = 0.0
    confidence: int = 0
    raw_text: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "weight_g": int(self.weight_g),
            "calories": int(self.calories),
            "protein": float(self.protein),
            "fat": float(self.fat),
            "carbs": float(self.carbs),
            "confidence": int(self.confidence),
        }


DISH_PROMPT = """Ты — помощник по оценке питания. По фото готового блюда оцени порцию.

Верни СТРОГО один JSON-объект без markdown и без текста вокруг:
{"name": "str", "weight_g": int, "calories": int, "protein": float, "fat": float, "carbs": float, "confidence": int}

Правила:
- name — краткое название блюда на русском
- weight_g — примерный вес съедобной части порции в граммах
- calories, protein, fat, carbs — оценка на ВСЮ порцию (не на 100 г)
- confidence — уверенность от 0 до 100
- Если еды не видно, всё равно верни JSON с name="Не распознано", нулями и низким confidence
"""

LABEL_PROMPT = """Ты — помощник по чтению этикеток продуктов. На фото таблица пищевой ценности / этикетка.

Верни СТРОГО один JSON-объект без markdown и без текста вокруг:
{"name": "str", "weight_g": int, "calories": int, "protein": float, "fat": float, "carbs": float, "confidence": int}

Правила:
- name — название продукта, если читается, иначе "Продукт с этикетки"
- Сначала извлеки значения НА 100 г. Если указана порция — можешь заполнить weight_g размером порции,
  а calories/protein/fat/carbs посчитай НА ПОРЦИЮ (пересчитай из 100 г). Если порции нет — weight_g=100 и КБЖУ на 100 г.
- protein, fat, carbs — в граммах; calories — в ккал
- confidence — насколько чётко читается этикетка (0–100)
- Не выдумывай цифры, которых нет на этикетке: при сомнении снижай confidence
"""


def _guess_mime(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    if mime and mime.startswith("image/"):
        return mime
    suffix = path.suffix.lower()
    return {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
        ".gif": "image/gif",
        ".bmp": "image/bmp",
    }.get(suffix, "image/jpeg")


def image_file_to_data_url(path: str | Path) -> str:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Файл не найден: {path}")
    data = path.read_bytes()
    if len(data) > 15 * 1024 * 1024:
        raise ValueError("Файл слишком большой (макс. ~15 МБ)")
    b64 = base64.b64encode(data).decode("ascii")
    mime = _guess_mime(path)
    return f"data:{mime};base64,{b64}"


def image_bytes_to_data_url(data: bytes, mime: str = "image/jpeg") -> str:
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _extract_json_object(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    if not text:
        raise ValueError("Пустой ответ модели")

    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if fence:
        text = fence.group(1).strip()

    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        obj = json.loads(text[start : end + 1])
        if isinstance(obj, dict):
            return obj

    raise ValueError(f"Не удалось разобрать JSON из ответа модели: {text[:300]}")


def _coerce_result(data: dict[str, Any], raw: str) -> FoodResult:
    def num(key: str, default: float = 0.0) -> float:
        v = data.get(key, default)
        try:
            return float(v)
        except (TypeError, ValueError):
            return float(default)

    conf = int(round(num("confidence", 0)))
    conf = max(0, min(100, conf))

    return FoodResult(
        name=str(data.get("name") or "Неизвестно").strip()[:120],
        weight_g=max(0, int(round(num("weight_g", 0)))),
        calories=max(0, int(round(num("calories", 0)))),
        protein=max(0.0, round(num("protein", 0), 1)),
        fat=max(0.0, round(num("fat", 0), 1)),
        carbs=max(0.0, round(num("carbs", 0), 1)),
        confidence=conf,
        raw_text=raw,
    )


class FoodVisionAnalyzer:
    def __init__(self, config: Optional[VisionConfig] = None):
        self.config = config or VisionConfig.online()

    def set_config(self, config: VisionConfig) -> None:
        self.config = config

    def apply_preset(self, mode: BackendMode, **overrides: Any) -> None:
        if mode == "local":
            cfg = VisionConfig.local()
        else:
            cfg = VisionConfig.online()
        for k, v in overrides.items():
            if hasattr(cfg, k) and v is not None and str(v).strip() != "":
                setattr(cfg, k, v)
        self.config = cfg

    def _client(self) -> OpenAI:
        return OpenAI(
            base_url=self.config.base_url.rstrip("/"),
            api_key=self.config.api_key or "no-key",
            timeout=self.config.timeout,
        )

    def analyze_data_url(
        self,
        data_url: str,
        photo_type: PhotoType = "dish",
    ) -> FoodResult:
        prompt = LABEL_PROMPT if photo_type == "label" else DISH_PROMPT
        client = self._client()

        response = client.chat.completions.create(
            model=self.config.model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": data_url},
                        },
                    ],
                }
            ],
            temperature=0.2,
            max_tokens=800,
        )

        raw = ""
        try:
            raw = response.choices[0].message.content or ""
        except (IndexError, AttributeError):
            raw = str(response)

        data = _extract_json_object(raw)
        return _coerce_result(data, raw)

    def analyze_file(
        self,
        path: str | Path,
        photo_type: PhotoType = "dish",
    ) -> FoodResult:
        data_url = image_file_to_data_url(path)
        return self.analyze_data_url(data_url, photo_type=photo_type)


def analyze_food_image(
    path: str | Path,
    *,
    mode: BackendMode = "online",
    photo_type: PhotoType = "dish",
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
) -> FoodResult:
    analyzer = FoodVisionAnalyzer()
    overrides = {}
    if base_url:
        overrides["base_url"] = base_url
    if api_key is not None:
        overrides["api_key"] = api_key
    if model:
        overrides["model"] = model
    analyzer.apply_preset(mode, **overrides)
    return analyzer.analyze_file(path, photo_type=photo_type)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Распознавание КБЖУ по фото")
    parser.add_argument("image", help="Путь к PNG/JPG/WEBP")
    parser.add_argument("--mode", choices=["online", "local"], default="online")
    parser.add_argument("--type", choices=["dish", "label"], default="dish")
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--api-key", default=None)
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    result = analyze_food_image(
        args.image,
        mode=args.mode,
        photo_type=args.type,
        base_url=args.base_url,
        api_key=args.api_key,
        model=args.model,
    )
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
