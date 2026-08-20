from __future__ import annotations

import argparse
import math
from collections import deque
from pathlib import Path

from PIL import Image


CELL_W = 192
CELL_H = 208
COLS = 8
ROWS = 11
SHEET_W = CELL_W * COLS
SHEET_H = CELL_H * ROWS


def remove_connected_light_background(image: Image.Image) -> Image.Image:
    """Remove the generated checkerboard without erasing enclosed white details."""
    rgb = image.convert("RGB")
    width, height = rgb.size
    pixels = rgb.load()
    visited = bytearray(width * height)
    queue: deque[tuple[int, int]] = deque()

    def looks_like_background(x: int, y: int) -> bool:
        r, g, b = pixels[x, y]
        return min(r, g, b) >= 214 and max(r, g, b) - min(r, g, b) <= 18

    def enqueue(x: int, y: int) -> None:
        index = y * width + x
        if visited[index] or not looks_like_background(x, y):
            return
        visited[index] = 1
        queue.append((x, y))

    for x in range(width):
        enqueue(x, 0)
        enqueue(x, height - 1)
    for y in range(height):
        enqueue(0, y)
        enqueue(width - 1, y)

    while queue:
        x, y = queue.popleft()
        if x:
            enqueue(x - 1, y)
        if x + 1 < width:
            enqueue(x + 1, y)
        if y:
            enqueue(x, y - 1)
        if y + 1 < height:
            enqueue(x, y + 1)

    alpha = Image.new("L", (width, height), 255)
    alpha_pixels = alpha.load()
    for y in range(height):
        row = y * width
        for x in range(width):
            if visited[row + x]:
                alpha_pixels[x, y] = 0

    # A small blur-like edge expansion is avoided so the dark anime outline remains crisp.
    rgba = image.convert("RGBA")
    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    if bbox is None:
        raise ValueError("Background removal produced an empty image")
    return rgba.crop(bbox)


def transformed_frame(
    base: Image.Image,
    *,
    scale: float = 1.0,
    rotation: float = 0.0,
    mirror: bool = False,
) -> Image.Image:
    frame = base.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if mirror else base
    target_w = max(1, round(frame.width * scale))
    target_h = max(1, round(frame.height * scale))
    frame = frame.resize((target_w, target_h), Image.Resampling.LANCZOS)
    if rotation:
        frame = frame.rotate(rotation, Image.Resampling.BICUBIC, expand=True)
    return frame


def frame_spec(row: int, column: int) -> tuple[float, float, int, int, bool]:
    phase = column / COLS * math.tau
    bob = round(math.sin(phase) * 4)
    sway = round(math.cos(phase) * 3)

    if row == 0:  # idle
        return 1.00, math.sin(phase) * 1.2, sway, bob, False
    if row == 1:  # running right
        return 0.98, -3 + math.sin(phase) * 2, sway + 4, abs(bob) - 3, False
    if row == 2:  # running left
        return 0.98, 3 - math.sin(phase) * 2, sway - 4, abs(bob) - 3, True
    if row == 3:  # waving / greeting
        return 1.00, (-4, 2, 5, -1, -4, 2, 5, -1)[column], sway, bob - 1, False
    if row == 4:  # jumping
        jump = (0, -10, -18, -10, 0, -10, -18, -10)[column]
        return 0.98 + (0.03 if jump < -10 else 0), 0, 0, jump, False
    if row == 5:  # failed / flustered
        return 0.98, (-9, -7, -5, -3, 3, 5, 7, 9)[column], sway, 7 + abs(bob), False
    if row == 6:  # waiting
        return 0.99, math.sin(phase) * 0.7, round(sway / 2), round(bob / 2) + 2, False
    if row == 7:  # running forward
        return 1.00 + math.sin(phase) * 0.025, math.sin(phase) * 1.5, sway, abs(bob) - 4, False
    if row == 8:  # review / inspect
        return 1.02 + math.sin(phase) * 0.012, math.cos(phase) * 1.5, round(sway / 2), bob, False
    if row == 9:  # looking directions, first eight sectors
        angle = column / 8 * math.tau
        return 1.00, 0, round(math.sin(angle) * 5), round(-math.cos(angle) * 4), False
    # looking directions, remaining eight sectors
    angle = (column + 0.5) / 8 * math.tau
    return 1.00, 0, round(math.sin(angle) * 5), round(-math.cos(angle) * 4), False


def build(source: Path, output: Path, preview: Path | None) -> None:
    source_image = Image.open(source)
    cutout = remove_connected_light_background(source_image)

    # Fit the character into a Codex cell with a little breathing room.
    max_w, max_h = 172, 184
    fit = min(max_w / cutout.width, max_h / cutout.height)
    base = cutout.resize(
        (round(cutout.width * fit), round(cutout.height * fit)),
        Image.Resampling.LANCZOS,
    )

    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), (0, 0, 0, 0))
    for row in range(ROWS):
        for column in range(COLS):
            scale, rotation, dx, dy, mirror = frame_spec(row, column)
            frame = transformed_frame(
                base,
                scale=scale,
                rotation=rotation,
                mirror=mirror,
            )
            x = column * CELL_W + (CELL_W - frame.width) // 2 + dx
            y = row * CELL_H + (CELL_H - frame.height) // 2 + dy
            sheet.alpha_composite(frame, (x, y))

    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, optimize=True)
    if preview is not None:
        preview.parent.mkdir(parents=True, exist_ok=True)
        sheet.crop((0, 0, CELL_W * 6, CELL_H)).save(preview, optimize=True)

    if sheet.size != (1536, 2288):
        raise AssertionError(f"Unexpected spritesheet size: {sheet.size}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the Tachikoma Codex pet spritesheet")
    parser.add_argument("source", type=Path, help="Generated Tachikoma source PNG")
    parser.add_argument("--output", type=Path, default=Path("spritesheet.png"))
    parser.add_argument("--preview", type=Path, default=Path("preview-idle.png"))
    args = parser.parse_args()
    build(args.source, args.output, args.preview)


if __name__ == "__main__":
    main()
