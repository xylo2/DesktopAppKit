# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Utilisateur_A
"""Rendu antialiasé et calcul de rognage du texte pour CleanDropdown."""

import tkinter as tk
from tkinter import font as tkfont
from typing import Any, Dict, Tuple

_DROPDOWN_IMAGE_CACHE: Dict[Tuple[int, int, int, str, str, str], Any] = {}


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convertit une couleur hexadécimale #RRGGBB en tuple (R, G, B)."""
    h: str = hex_color.lstrip("#")
    return (255, 255, 255) if len(h) != 6 else (int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _rasterize_rounded_ppm(
    w: int, h: int, bg_rgb: Tuple[int, int, int],
    bd_rgb: Tuple[int, int, int], btn_rgb: Tuple[int, int, int],
) -> bytes:
    """Génère le tampon binaire PPM antialiasé 4x du fond arrondi."""
    rad, bw, btn_start_x = 8.0, 1.2, float(w - 36)
    cx, cy = (w - 1.0) / 2.0, (h - 1.0) / 2.0
    hx, hy = cx - rad, cy - rad
    subs: Tuple[float, float] = (-0.25, 0.25)
    buf = bytearray(w * h * 3)
    idx: int = 0
    for y in range(h):
        for x in range(w):
            r_acc = g_acc = b_acc = 0
            for sy in subs:
                dy: float = max(0.0, abs((y + sy) - cy) - hy)
                for sx in subs:
                    px: float = x + sx
                    dx: float = max(0.0, abs(px - cx) - hx)
                    dist: float = (dx * dx + dy * dy) ** 0.5 - rad
                    c = bg_rgb if dist > 0.0 else (bd_rgb if dist > -bw else (btn_rgb if px >= btn_start_x else (255, 255, 255)))
                    r_acc += c[0]
                    g_acc += c[1]
                    b_acc += c[2]
            buf[idx], buf[idx + 1], buf[idx + 2] = r_acc >> 2, g_acc >> 2, b_acc >> 2
            idx += 3
    return f"P6\n{w} {h}\n255\n".encode("ascii") + bytes(buf)


def render_rounded_dropdown_image(
    master: tk.Misc, width: int, height: int,
    border_hex: str, btn_bg_hex: str, card_bg_hex: str = "#ffffff",
) -> Any:
    """Génère et met en cache une tk.PhotoImage PPM à coins arrondis."""
    w, h = max(40, width), max(20, height)
    cache_key = (id(master.winfo_toplevel()), w, h, border_hex, btn_bg_hex, card_bg_hex)
    if (cached := _DROPDOWN_IMAGE_CACHE.get(cache_key)) is not None:
        return cached
    raw_ppm: bytes = _rasterize_rounded_ppm(w, h, hex_to_rgb(card_bg_hex), hex_to_rgb(border_hex), hex_to_rgb(btn_bg_hex))
    try:
        photo = tk.PhotoImage(master=master, data=raw_ppm, format="PPM")
        _DROPDOWN_IMAGE_CACHE[cache_key] = photo
        return photo
    except tk.TclError:
        return None


def fit_dropdown_label(raw_text: str, avail_px: int, font_pt: int) -> str:
    """Rogne le libellé avec '…' pour ne jamais empiéter sur la flèche."""
    if avail_px <= 16 or not raw_text:
        return ""
    try:
        f_obj = tkfont.Font(family="Segoe UI", size=font_pt)
        if f_obj.measure(raw_text) <= avail_px:
            return raw_text
        trimmed: str = raw_text
        while len(trimmed) > 1 and f_obj.measure(trimmed + "…") > avail_px:
            trimmed = trimmed[:-1]
        return f"{trimmed}…"
    except tk.TclError:
        max_chars: int = max(4, avail_px // 7)
        return raw_text if len(raw_text) <= max_chars else f"{raw_text[:max_chars - 1]}…"
