#!/usr/bin/env python3
"""Interactive text-to-2D-CAD prototype using Ollama + Qwen."""
from datetime import datetime
from pathlib import Path

from ollama_client import extract_parameters
from geometry import validate_and_normalize
from renderer import render_plate, render_l_bracket

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"

WELCOME = """
============================================================
  TEXT-TO-CAD | Qwen + Ollama
  Поддерживаемые детали:
    1. Монтажная пластина с четырьмя отверстиями (2 x 2)
    2. Г-образная пластина
  Единицы измерения: все числовые значения трактуются как мм.
  Введите 'выход' или 'exit' для завершения.
============================================================
"""

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(WELCOME)
    print("Предупреждение: единицы измерения в запросе игнорируются.")
    print("Все значения автоматически считаются миллиметрами.\n")

    while True:
        try:
            request = input("Задача > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nЗавершение работы.")
            break

        if not request:
            continue
        if request.lower() in {"выход", "exit", "quit", "q"}:
            print("Завершение работы.")
            break

        print("\nИИ анализирует запрос...")
        try:
            extracted = extract_parameters(request)
        except Exception as exc:
            print(f"\nНе удалось обратиться к Ollama: {exc}")
            print("Проверьте, что Ollama запущена и модель доступна.\n")
            continue

        try:
            params = validate_and_normalize(extracted)
        except ValueError as exc:
            print(f"\nНе удалось создать деталь: {exc}\n")
            continue

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        filename = f"{params['kind']}_{timestamp}.png"
        output_path = OUTPUT_DIR / filename

        try:
            if params["kind"] == "mounting_plate":
                render_plate(params, output_path)
            elif params["kind"] == "l_plate":
                render_l_bracket(params, output_path)
            else:
                print("Не удалось создать деталь: неизвестный тип объекта.\n")
                continue
        except Exception as exc:
            print(f"\nОшибка при построении изображения: {exc}\n")
            continue

        print("\nГотово! Деталь успешно создана.")
        print(f"Тип: {params['kind']}")
        print(f"Файл: {output_path}")
        print("Единицы измерения: мм (независимо от единиц в запросе).\n")


if __name__ == "__main__":
    main()
