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
    if len(h) != 6:
        return (255, 255, 255)
    return (int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _sample_rounded_pixel(
    x: int,
    y: int,
    geom: Tuple[float, float, float, float, float],
    palette: Tuple[Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int]],
) -> Tuple[int, int, int]:
    """Calcule la couleur antialiasée 4x du pixel (x, y) du fond arrondi."""
    cx, cy, hx, hy, btn_start_x = geom
    bg_rgb, bd_rgb, btn_rgb = palette
    rad, bw = 8.0, 1.2
    r_acc = g_acc = b_acc = 0
    for sy in (-0.25, 0.25):
        dy: float = max(0.0, abs((y + sy) - cy) - hy)
        for sx in (-0.25, 0.25):
            px: float = x + sx
            dx: float = max(0.0, abs(px - cx) - hx)
            dist: float = (dx * dx + dy * dy) ** 0.5 - rad
            if dist > 0.0:
                c = bg_rgb
            elif dist > -bw:
                c = bd_rgb
            elif px >= btn_start_x:
                c = btn_rgb
            else:
                c = (255, 255, 255)
            r_acc += c[0]
            g_acc += c[1]
            b_acc += c[2]
    return (r_acc >> 2, g_acc >> 2, b_acc >> 2)


def _rasterize_rounded_ppm(
    w: int,
    h: int,
    bg_rgb: Tuple[int, int, int],
    bd_rgb: Tuple[int, int, int],
    btn_rgb: Tuple[int, int, int],
) -> bytes:
    """Génère le tampon binaire PPM antialiasé 4x du fond arrondi."""
    cx, cy = (w - 1.0) / 2.0, (h - 1.0) / 2.0
    geom = (cx, cy, cx - 8.0, cy - 8.0, float(w - 36))
    palette = (bg_rgb, bd_rgb, btn_rgb)
    buf = bytearray(w * h * 3)
    idx: int = 0
    for y in range(h):
        for x in range(w):
            rgb = _sample_rounded_pixel(x, y, geom, palette)
            buf[idx], buf[idx + 1], buf[idx + 2] = rgb
            idx += 3
    return f"P6\n{w} {h}\n255\n".encode("ascii") + bytes(buf)


def render_rounded_dropdown_image(
    master: tk.Misc,
    width: int,
    height: int,
    border_hex: str,
    btn_bg_hex: str,
    card_bg_hex: str = "#ffffff",
) -> Any:
    """Génère et met en cache une tk.PhotoImage PPM à coins arrondis."""
    w, h = max(40, width), max(20, height)
    cache_key = (id(master.winfo_toplevel()), w, h, border_hex, btn_bg_hex, card_bg_hex)
    if (cached := _DROPDOWN_IMAGE_CACHE.get(cache_key)) is not None:
        return cached
    raw_ppm: bytes = _rasterize_rounded_ppm(
        w, h, hex_to_rgb(card_bg_hex), hex_to_rgb(border_hex), hex_to_rgb(btn_bg_hex)
    )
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
        if len(raw_text) <= max_chars:
            return raw_text
        return f"{raw_text[: max_chars - 1]}…"


def populate_dropdown_items(
    inner: tk.Frame,
    values: list[str],
    cur_val: str,
    font_pt: int,
    text_color: str,
    on_choose: Any,
) -> None:
    """Remplit les options cliquables dans le menu flottant."""
    for val in values:
        is_cur: bool = val == cur_val
        item_lbl = tk.Label(
            inner,
            text=val,
            bg="#eff6ff" if is_cur else "#ffffff",
            fg="#1d4ed8" if is_cur else text_color,
            font=("Segoe UI", font_pt, "bold" if is_cur else "normal"),
            anchor="w",
            padx=12,
            pady=5,
            cursor="hand2",
        )
        item_lbl.pack(fill="x")
        item_lbl.bind(
            "<Enter>",
            lambda _e, lbl=item_lbl: lbl.configure(bg="#eff6ff", fg="#1d4ed8"),
        )
        item_lbl.bind(
            "<Leave>",
            lambda _e, lbl=item_lbl, sel=is_cur: lbl.configure(
                bg="#eff6ff" if sel else "#ffffff",
                fg="#1d4ed8" if sel else text_color,
            ),
        )
        item_lbl.bind("<Button-1>", lambda _e, v=val: on_choose(v))
