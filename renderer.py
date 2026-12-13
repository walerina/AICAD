"""2D drawing generation with Matplotlib."""
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from pathlib import Path


def _dimension(ax, start, end, offset, text, horizontal=True):
    """Draw a simple dimension line with arrowheads."""
    if horizontal:
        y = offset
        ax.annotate("", xy=(end, y), xytext=(start, y),
                    arrowprops=dict(arrowstyle="<->", lw=1.0, color="black"))
        ax.text((start + end) / 2, y, text, ha="center", va="bottom",
                fontsize=9, bbox=dict(facecolor="white", edgecolor="none", pad=1))
    else:
        x = offset
        ax.annotate("", xy=(x, end), xytext=(x, start),
                    arrowprops=dict(arrowstyle="<->", lw=1.0, color="black"))
        ax.text(x, (start + end) / 2, text, ha="left", va="center",
                rotation=90, fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))


def render_plate(params, output_path):
    width = params["width"]
    length = params["length"]
    diameter = params["hole_diameter"]
    radius = diameter / 2

    fig, ax = plt.subplots(figsize=(10, 7), dpi=160)
    ax.add_patch(Rectangle((0, 0), length, width, fill=False, lw=2.0))
    for x in params["hole_centers_x"]:
        for y in params["hole_centers_y"]:
            ax.add_patch(Circle((x, y), radius, fill=False, lw=1.7))
            ax.plot([x - radius * 0.35, x + radius * 0.35], [y, y],
                    lw=0.6, color="gray")
            ax.plot([x, x], [y - radius * 0.35, y + radius * 0.35],
                    lw=0.6, color="gray")

    margin_x = max(length * 0.18, 12)
    margin_y = max(width * 0.28, 12)
    _dimension(ax, 0, length, -margin_y * 0.65, f"{length} мм", True)
    _dimension(ax, 0, width, -margin_x * 0.65, f"{width} мм", False)
    ax.text(length / 2, width + margin_y * 0.45,
            f"Монтажная пластина | 4 отверстия Ø{diameter} мм",
            ha="center", va="bottom", fontsize=11, weight="bold")
    ax.text(length / 2, -margin_y * 1.35,
            f"Расположение отверстий: 2 × 2; sₓ = L/3; sᵧ = W/3",
            ha="center", va="top", fontsize=8, color="dimgray")

    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-margin_x, length + margin_x)
    ax.set_ylim(-margin_y * 1.8, width + margin_y)
    ax.set_title("2D CAD — монтажная пластина", pad=12)
    ax.set_xlabel("X, мм")
    ax.set_ylabel("Y, мм")
    ax.grid(True, linestyle=":", linewidth=0.5, alpha=0.5)
    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)


def render_l_bracket(params, output_path):
    short = params["short_length"]
    long = params["long_length"]
    width = params["width"]

    # Outer extents are long_length (X) and short_length (Y).
    points = [
        (0, 0), (long, 0), (long, width),
        (width, width), (width, short), (0, short)
    ]

    fig, ax = plt.subplots(figsize=(10, 7), dpi=160)
    ax.add_patch(Polygon(points, closed=True, fill=False, lw=2.0))
    mx = max(long * 0.18, 12)
    my = max(short * 0.25, 12)

    _dimension(ax, 0, long, -my * 0.65, f"{long} мм", True)
    _dimension(ax, 0, short, -mx * 0.65, f"{short} мм", False)
    ax.text(long / 2, short + my * 0.45,
            f"Г-образная пластина | ширина полок {width} мм",
            ha="center", va="bottom", fontsize=11, weight="bold")

    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-mx, long + mx)
    ax.set_ylim(-my * 1.5, short + my)
    ax.set_title("2D CAD — Г-образная пластина", pad=12)
    ax.set_xlabel("X, мм")
    ax.set_ylabel("Y, мм")
    ax.grid(True, linestyle=":", linewidth=0.5, alpha=0.5)
    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)
