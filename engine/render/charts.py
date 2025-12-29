from __future__ import annotations

import io
from dataclasses import dataclass
from typing import List, Sequence

from PIL import Image, ImageDraw, ImageFont


@dataclass
class Series:
    label: str
    values: List[float]
    color: str


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in [
        "/System/Library/Fonts/Supplemental/Avenir Next.ttf",
        "/Library/Fonts/Avenir Next.ttf",
    ]:
        try:
            return ImageFont.truetype(path, size=size)
        except Exception:
            continue
    return ImageFont.load_default()


def render_grouped_bars(
    series: Sequence[Series],
    width: int = 1400,
    height: int = 900,
    background: str | None = None,
    show_values: bool = False,
    labels: Sequence[str] | None = None,
    label_color: str | None = None,
    value_color: str | None = None,
) -> bytes:
    if background is None:
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        text_color = (240, 240, 240)
    else:
        img = Image.new("RGB", (width, height), _hex_to_rgb(background))
        text_color = (230, 230, 230)
    if label_color:
        text_color = _hex_to_rgb(label_color)
    if value_color:
        value_text_color = _hex_to_rgb(value_color)
    else:
        value_text_color = text_color
    draw = ImageDraw.Draw(img)

    margin_x = int(width * 0.08)
    margin_top = int(height * 0.14)
    margin_bottom = int(height * 0.18)
    chart_w = width - margin_x * 2
    chart_h = height - margin_top - margin_bottom

    label_font = _load_font(20)
    if labels:
        max_h = 0
        for label in labels:
            bbox = draw.textbbox((0, 0), str(label), font=label_font)
            max_h = max(max_h, bbox[3] - bbox[1])
        extra_bottom = max_h + 16
        if extra_bottom > margin_bottom:
            chart_h -= extra_bottom - margin_bottom
            margin_bottom = extra_bottom

    max_val = max((max(s.values) for s in series if s.values), default=1.0)
    max_val = max(max_val, 1.0)

    n_groups = max((len(s.values) for s in series), default=1)
    n_series = max(len(series), 1)
    group_gap = chart_w / (n_groups + 1)
    bar_w = group_gap * 0.22
    series_gap = bar_w * 0.25

    for i in range(n_groups):
        group_x = margin_x + group_gap * (i + 1)
        for j, s in enumerate(series):
            if i >= len(s.values):
                continue
            val = s.values[i]
            bar_h = int((val / max_val) * chart_h)
            x0 = group_x + (j - (n_series - 1) / 2) * (bar_w + series_gap)
            y0 = margin_top + (chart_h - bar_h)
            x1 = x0 + bar_w
            y1 = margin_top + chart_h
            draw.rounded_rectangle(
                [x0, y0, x1, y1], radius=int(bar_w * 0.45), fill=_hex_to_rgb(s.color)
            )
            if show_values:
                font = _load_font(22)
                txt = f"{int(val):,}".replace(",", " ")
                bbox = draw.textbbox((0, 0), txt, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.text(
                    (x0 + (bar_w - tw) / 2, y0 - th - 6),
                    txt,
                    fill=value_text_color,
                    font=font,
                )

        if labels and i < len(labels):
            label = labels[i]
            bbox = draw.textbbox((0, 0), label, font=label_font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.text(
                (group_x - tw / 2, margin_top + chart_h + 8),
                label,
                fill=text_color,
                font=label_font,
            )

    dot_y = int(height * 0.08)
    dot_x = int(width * 0.45)
    dot_gap = int(width * 0.08)
    dot_r = int(width * 0.012)
    legend_font = _load_font(18)
    for idx, s in enumerate(series):
        cx = dot_x + idx * dot_gap
        cy = dot_y
        draw.ellipse(
            [cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r],
            fill=_hex_to_rgb(s.color),
        )
        label = s.label
        bbox = draw.textbbox((0, 0), label, font=legend_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(
            (cx + dot_r + 8, cy - th / 2),
            label,
            fill=text_color,
            font=legend_font,
        )

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


def render_timeline_cards(
    labels: Sequence[str],
    values: Sequence[str],
    primary_color: str,
    width: int = 1200,
    height: int = 220,
    background: str | None = None,
    highlight_index: int | None = None,
) -> bytes:
    if background is None:
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        bg_rgb = None
    else:
        img = Image.new("RGB", (width, height), _hex_to_rgb(background))
        bg_rgb = _hex_to_rgb(background)
    draw = ImageDraw.Draw(img)

    n = max(len(labels), 1)
    gap = int(width * 0.01)
    card_w = int((width - gap * (n + 1)) / n)
    card_h = int(height * 0.8)
    top = int((height - card_h) / 2)
    font_label = _load_font(16)
    font_value = _load_font(20)

    for i in range(n):
        x0 = gap + i * (card_w + gap)
        y0 = top
        x1 = x0 + card_w
        y1 = y0 + card_h
        is_highlight = highlight_index is not None and i == highlight_index
        fill = _hex_to_rgb(primary_color) if is_highlight else (255, 255, 255)
        outline = _hex_to_rgb(primary_color) if not is_highlight else fill
        draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=fill, outline=outline, width=2)

        label = labels[i] if i < len(labels) else ""
        value = values[i] if i < len(values) else "—"
        label_color = (255, 255, 255) if is_highlight else (90, 90, 90)
        value_color = (255, 255, 255) if is_highlight else (30, 30, 30)

        bbox = draw.textbbox((0, 0), label, font=font_label)
        lw = bbox[2] - bbox[0]
        draw.text((x0 + (card_w - lw) / 2, y0 + 10), label, fill=label_color, font=font_label)

        bbox = draw.textbbox((0, 0), value, font=font_value)
        vw = bbox[2] - bbox[0]
        draw.text((x0 + (card_w - vw) / 2, y0 + card_h / 2), value, fill=value_color, font=font_value)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()
