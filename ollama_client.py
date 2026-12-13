"""Communication with the local Ollama chat API."""
import json
import os
import re
import urllib.request
import urllib.error

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")

SYSTEM_PROMPT = r"""
Ты — модуль извлечения параметров для простого 2D CAD-генератора.
Твоя задача — понять свободно сформулированный запрос и вернуть ТОЛЬКО JSON.
Не вычисляй размеры, не додумывай отсутствующие параметры, не исправляй значения.

Поддерживаются ТОЛЬКО два типа:
1) mounting_plate — монтажная пластина с отверстиями.
   Обязательные поля: width, length, hole_diameter.
   В запросе width может называться шириной, length — длиной или высотой.
   Эта деталь в текущей версии всегда имеет четыре отверстия, расположенных 2x2.
2) l_plate — Г-образная плоская пластина без отверстий.
   Обязательные поля: short_length, long_length, width.
   short_length и long_length — две внешние длины Г-образной детали;
   width — одинаковая ширина обеих полок.

Если пользователь просит иной объект, верни kind="unsupported".
Если тип детали невозможно определить, верни kind="unknown".
Если параметр не найден, соответствующее поле должно быть null.
Не превращай десятичные значения в целые и не округляй.
Игнорируй единицы измерения: числа передавай как есть.
Если параметр упомянут, но значение неясно, верни null.

Формат JSON:
{
  "kind": "mounting_plate" | "l_plate" | "unsupported" | "unknown",
  "width": integer_or_number_or_null,
  "length": integer_or_number_or_null,
  "hole_diameter": integer_or_number_or_null,
  "short_length": integer_or_number_or_null,
  "long_length": integer_or_number_or_null
}
"""


def _extract_json(text):
    """Parse JSON even if the model accidentally wraps it in markdown."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError(f"Модель вернула ответ не в формате JSON: {text[:500]}")
        return json.loads(match.group(0))


def extract_parameters(user_request):
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "format": "json",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_request},
        ],
        "options": {"temperature": 0}
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama вернула HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Не удалось подключиться к {OLLAMA_URL}: {exc}") from exc

    content = result.get("message", {}).get("content", "")
    if not content:
        raise ValueError("Ollama вернула пустой ответ.")
    parsed = _extract_json(content)
    if not isinstance(parsed, dict):
        raise ValueError("Ожидался JSON-объект с параметрами детали.")
    return parsed
