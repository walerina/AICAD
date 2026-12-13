"""Deterministic validation and normalization of extracted dimensions."""

PLATE_FIELDS = {
    "width": "ширина",
    "length": "длина",
    "hole_diameter": "диаметр отверстий",
}
L_FIELDS = {
    "short_length": "короткая длина",
    "long_length": "длинная длина",
    "width": "ширина",
}


def _positive_integer(value, field_name):
    if value is None:
        raise ValueError(f"Параметр не обнаружен: {field_name}.")
    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(
            f"Некорректное значение параметра «{field_name}»: "
            f"принимаются только целые числа. Получено: {value!r}."
        )
    if value <= 0:
        raise ValueError(
            f"Некорректное значение параметра «{field_name}»: "
            "значение должно быть положительным и не равным нулю."
        )
    return value


def validate_and_normalize(data):
    kind = data.get("kind")

    if kind in {"unsupported", "unknown", None, ""}:
        raise ValueError(
            "Объект не распознан или не поддерживается. "
            "Доступны только монтажная пластина с отверстиями "
            "и Г-образная пластина."
        )

    if kind == "mounting_plate":
        p = {
            key: _positive_integer(data.get(key), label)
            for key, label in PLATE_FIELDS.items()
        }
        width, length, diameter = p["width"], p["length"], p["hole_diameter"]

        # Explicit user-requested basic condition: two diameters must fit.
        if 2 * diameter > width:
            raise ValueError(
                f"Некорректная геометрия: два диаметра отверстий "
                f"({2 * diameter} мм) больше ширины пластины ({width} мм)."
            )
        if 2 * diameter > length:
            raise ValueError(
                f"Некорректная геометрия: два диаметра отверстий "
                f"({2 * diameter} мм) больше длины пластины ({length} мм)."
            )

        # Layout convention: s = dimension / 3; hole centers at 0.5s
        # and 2.5s from each edge. Check that circles remain inside the plate.
        sx, sy = length / 3.0, width / 3.0
        edge_center_x, edge_center_y = 0.5 * sx, 0.5 * sy
        radius = diameter / 2.0
        if radius > edge_center_x or radius > edge_center_y:
            raise ValueError(
                "Некорректная геометрия: при стандартном расположении "
                "отверстия выходят за край пластины. Увеличьте длину/ширину "
                "или уменьшите диаметр отверстий."
            )

        p.update({
            "kind": kind,
            "s_x": sx,
            "s_y": sy,
            "hole_centers_x": [0.5 * sx, 2.5 * sx],
            "hole_centers_y": [0.5 * sy, 2.5 * sy],
            "hole_diameter": diameter,
        })
        return p

    if kind == "l_plate":
        p = {
            key: _positive_integer(data.get(key), label)
            for key, label in L_FIELDS.items()
        }
        if p["width"] >= min(p["short_length"], p["long_length"]):
            raise ValueError(
                "Некорректная геометрия: ширина полки должна быть меньше "
                "обеих внешних длин, иначе Г-образная форма не получится."
            )
        p["kind"] = kind
        return p

    raise ValueError(
        "Объект не поддерживается. Доступны только монтажная пластина "
        "с отверстиями и Г-образная пластина."
    )
