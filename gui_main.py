#!/usr/bin/env python3
"""
gui_main.py — Interfaz gráfica con visualizaciones Canvas interactivas.
Ejecutar: python3 gui_main.py
"""

import math
import os
import sys
import subprocess
import tkinter as tk
from tkinter import scrolledtext, messagebox

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.escitala import encrypt as esc_encrypt, decrypt as esc_decrypt
from modules.clases_equivalencia import equivalence_class, all_classes
from modules.propiedades_zn import check_commutative, check_associative, check_distributive
from modules.reducibilidad import compute_sum_steps, compute_product_steps
from modules.restos_negativos import positive_remainder, steps_negative_remainder
from modules.vernam_baudot import (
    message_to_codes, generate_key, vernam_steps, code_to_display,
    BAUDOT_TABLE, CHAR_TO_BAUDOT, code_to_bits,
)

# COLORES
BG      = "#1e1e2e"
SIDEBAR = "#181825"
CARD    = "#2a2a3c"
SURFACE = "#313244"
ACCENT  = "#cba6f7"
TEXT    = "#cdd6f4"
SUBTEXT = "#a6adc8"
GREEN   = "#a6e3a1"
RED     = "#f38ba8"
YELLOW  = "#f9e2af"
CYAN    = "#89dceb"
BLUE    = "#89b4fa"
CRUST   = "#11111b"

MONO  = ("Courier New", 15)
SANS  = ("Helvetica", 15)
TITLE = ("Helvetica", 20, "bold")
HDR   = ("Helvetica", 15, "bold")
SMALL = ("Helvetica", 13)


_COL_COLORS = [ACCENT, BLUE, GREEN, YELLOW, CYAN, RED,
               "#fab387", "#94e2d5", "#eba0ac", "#b4befe",
               "#cba6f7", "#89b4fa", "#a6e3a1", "#f9e2af"]


# TEXTO QUE SE MUESTRA EN LA PANTALLA
class OutputText(scrolledtext.ScrolledText):
    _TAGS = {
        "accent":  {"foreground": ACCENT},
        "green":   {"foreground": GREEN},
        "red":     {"foreground": RED},
        "yellow":  {"foreground": YELLOW},
        "cyan":    {"foreground": CYAN},
        "blue":    {"foreground": BLUE},
        "subtext": {"foreground": SUBTEXT},
        "bold":    {"font": ("Courier New", 15, "bold")},
        "ba":      {"foreground": ACCENT,  "font": ("Courier New", 15, "bold")},
        "bg":      {"foreground": GREEN,   "font": ("Courier New", 15, "bold")},
        "br":      {"foreground": RED,     "font": ("Courier New", 15, "bold")},
        "by":      {"foreground": YELLOW,  "font": ("Courier New", 15, "bold")},
        "bc":      {"foreground": CYAN,    "font": ("Courier New", 15, "bold")},
    }

    def __init__(self, parent, **kw):
        defaults = dict(font=MONO, bg=CRUST, fg=TEXT, insertbackground=TEXT,
                        relief=tk.FLAT, padx=12, pady=10, state=tk.DISABLED,
                        wrap=tk.NONE)
        defaults.update(kw)
        super().__init__(parent, **defaults)
        for tag, cfg in self._TAGS.items():
            self.tag_configure(tag, **cfg)

    def clear(self):
        self.configure(state=tk.NORMAL)
        self.delete("1.0", tk.END)

    def w(self, text, *tags):
        self.configure(state=tk.NORMAL)
        self.insert(tk.END, text, tags or ())

    def wl(self, text="", *tags):
        self.w(text + "\n", *tags)

    def done(self):
        self.configure(state=tk.DISABLED)
        self.see("1.0")

    def sep(self, char="─", n=70):
        self.wl(char * n, "accent")

    def hdr(self, text):
        self.sep("═")
        self.wl(f"  {text}", "ba")
        self.sep("═")
        self.wl()


# FUNCIONES AUXILIARES
def _lbl(parent, text, fg=TEXT, font=SANS, **kw):
    return tk.Label(parent, text=text, bg=CARD, fg=fg, font=font, **kw)

def _entry(parent, var, width=32):
    return tk.Entry(parent, textvariable=var, bg=SURFACE, fg=TEXT,
                    insertbackground=TEXT, relief=tk.FLAT, font=MONO, width=width)

def _spin(parent, var, from_=0, to=99, width=8):
    return tk.Spinbox(parent, textvariable=var, from_=from_, to=to,
                      bg=SURFACE, fg=TEXT, buttonbackground=SURFACE,
                      relief=tk.FLAT, font=MONO, width=width)

def _nav_label(parent, text, command):
    lbl = tk.Label(parent, text=text, bg=SIDEBAR, fg=SUBTEXT,
                   font=SANS, anchor="w", padx=16, pady=9, cursor="hand2")
    lbl.pack(fill=tk.X)
    lbl.bind("<Button-1>", lambda e: command())
    lbl.bind("<Enter>",    lambda e: lbl.configure(bg=SURFACE, fg=TEXT))
    lbl.bind("<Leave>",    lambda e: _nav_leave(lbl))
    return lbl

def _nav_leave(lbl):
    if getattr(lbl, "_active", False):
        lbl.configure(bg=SURFACE, fg=ACCENT)
    else:
        lbl.configure(bg=SIDEBAR, fg=SUBTEXT)

def _action_btn(parent, text, cmd, bg=ACCENT, fg=BG):
    frame = tk.Frame(parent, bg=bg, cursor="hand2", padx=2, pady=2)
    lbl = tk.Label(frame, text=f"  {text}  ", bg=bg, fg=fg,
                   font=HDR, pady=5, padx=6)
    lbl.pack()
    frame.bind("<Button-1>", lambda e: cmd())
    lbl.bind("<Button-1>",   lambda e: cmd())
    frame.bind("<Enter>", lambda e: [frame.configure(bg=SURFACE), lbl.configure(bg=SURFACE)])
    frame.bind("<Leave>", lambda e: [frame.configure(bg=bg), lbl.configure(bg=bg)])
    lbl.bind("<Enter>",   lambda e: [frame.configure(bg=SURFACE), lbl.configure(bg=SURFACE)])
    lbl.bind("<Leave>",   lambda e: [frame.configure(bg=bg), lbl.configure(bg=bg)])
    return frame

def _row(panel, row, label, widget, pady=4):
    tk.Label(panel, text=label, bg=CARD, fg=SUBTEXT, font=SANS).grid(
        row=row, column=0, sticky="w", padx=(0, 14), pady=pady)
    widget.grid(row=row, column=1, sticky="w", pady=pady)



class Screen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)

    def _header(self, title, subtitle=""):
        tk.Label(self, text=title, font=TITLE, bg=BG, fg=ACCENT).pack(pady=(16, 2))
        if subtitle:
            tk.Label(self, text=subtitle, font=SMALL, bg=BG, fg=SUBTEXT).pack(pady=(0, 8))

    def _input_panel(self):
        f = tk.Frame(self, bg=CARD, padx=22, pady=14)
        f.pack(fill=tk.X, padx=20, pady=(0, 8))
        return f

    def _canvas_area(self, height=220, label=""):
        """Area Canvas para visualizacion grafica del algoritmo."""
        outer = tk.Frame(self, bg=CRUST, padx=2, pady=2)
        outer.pack(fill=tk.X, padx=20, pady=(0, 6))
        if label:
            tk.Label(outer, text=label, bg=CRUST, fg=SUBTEXT,
                     font=("Helvetica", 13, "italic")).pack(anchor="w", padx=6, pady=(3, 0))
        c = tk.Canvas(outer, bg=CRUST, height=height, highlightthickness=0)
        c.pack(fill=tk.X)
        return c

    def _output(self):
        out = OutputText(self)
        out.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 14))
        return out


# ══════════════════════════════════════════════════════════════════════════════
# MODULO 1 — Escitala Lacedemonia
# ══════════════════════════════════════════════════════════════════════════════
class EscitalaScreen(Screen):
    def __init__(self, parent):
        super().__init__(parent)
        self._header("Escítala Lacedemonia",
                     "Cifrado por transposición columnar · bastón lacedemonio")
        panel = self._input_panel()
        self._msg  = tk.StringVar(value="ATACAREMOS AL ALBA")
        self._cols = tk.IntVar(value=4)
        _row(panel, 0, "Mensaje:", _entry(panel, self._msg, 44))
        _row(panel, 1, "Columnas (diámetro):", _spin(panel, self._cols, 2, 20, 5))
        _action_btn(panel, "Cifrar y analizar", self._run).grid(
            row=2, column=1, sticky="w", pady=(10, 0))
        self._canvas = self._canvas_area(
            230, "  ▸ Grilla: cada color = una columna · leer hacia abajo → texto cifrado")
        self._canvas.bind("<Configure>", lambda e: self._redraw())
        self._grid_data = None
        self._out = self._output()

    def _run(self):
        msg  = self._msg.get().strip()
        cols = self._cols.get()
        if not msg:
            messagebox.showwarning("Entrada vacía", "Ingrese un mensaje.")
            return
        clean = msg.upper().replace(" ", "")
        rows  = max(1, (len(clean) + cols - 1) // cols)
        cipher, grid, padded = esc_encrypt(msg, cols, rows)
        plain, _ = esc_decrypt(cipher, cols, rows)

        self._grid_data = (grid, cols, rows, padded)
        self.after(60, self._redraw)

        o = self._out
        o.clear()
        o.hdr("ESCÍTALA LACEDEMONIA — Transposición columnar")
        o.w("  Mensaje original : ", "bold"); o.wl(msg, "yellow")
        o.w("  Limpio / padded  : ", "bold"); o.wl(padded, "yellow")
        o.wl(f"  Clave (cols×rows): {cols} × {rows} = {cols*rows} posiciones\n", "cyan")
        o.sep()
        o.wl("  Grilla de cifrado — escritura fila por fila:\n", "bold")
        o.wl("    Col  " + "  ".join(f"[{c}]" for c in range(cols)), "cyan")
        for r in range(rows):
            o.w(f"    Fil{r}  ", "cyan")
            for c in range(cols):
                ch = grid[r][c]
                tag = "yellow" if ch != "_" else "subtext"
                o.w(f" {ch}  ", tag)
            o.wl()
        o.sep()
        o.wl("  Lectura columna por columna → texto cifrado:\n", "bold")
        for c in range(cols):
            col_str = "".join(grid[r][c] for r in range(rows))
            o.w(f"    Col [{c}]: ", "cyan"); o.wl(col_str, "green")
        o.sep()
        o.w("  Texto cifrado : ", "bold"); o.wl(cipher, "ba")
        ok = plain.upper() == clean
        o.w("  Descifrado    : ", "bold"); o.wl(plain, "green" if ok else "red")
        o.w(f"  {'✓' if ok else '✗'} Roundtrip  : ", "bg" if ok else "br")
        o.wl("correcto" if ok else "error", "bg" if ok else "br")
        o.sep()
        o.wl("  Difusión — desplazamiento de posición orig → cifrada:\n", "bold")
        o.wl(f"    {'Char':>4}  {'Pos orig':>9}  →  {'Pos cifra':>9}  {'Δ':>6}", "cyan")
        o.wl("    " + "─" * 40, "subtext")
        for orig_pos, ch in enumerate(padded):
            col = orig_pos % cols
            row = orig_pos // cols
            cpos  = col * rows + row
            delta = cpos - orig_pos
            sign  = "+" if delta >= 0 else ""
            o.wl(f"    {ch:>4}  {orig_pos:>9}  →  {cpos:>9}  {sign}{delta:>5}", "yellow")
        o.done()

    def _redraw(self):
        if self._grid_data is None:
            return
        grid, cols, rows, padded = self._grid_data
        c = self._canvas
        c.delete("all")
        W = c.winfo_width()
        H = c.winfo_height()
        if W < 20 or H < 20:
            return

        ML, MT, MB = 44, 32, 28
        avail_w = W - ML - 16
        avail_h = H - MT - MB
        cell_w = max(22, min(56, avail_w // cols))
        cell_h = max(22, min(46, avail_h // rows))
        grid_w = cols * cell_w
        start_x = ML + max(0, (avail_w - grid_w) // 2)
        start_y = MT

        for col in range(cols):
            x = start_x + col * cell_w + cell_w // 2
            clr = _COL_COLORS[col % len(_COL_COLORS)]
            c.create_text(x, MT - 16, text=f"C{col}", fill=clr,
                          font=("Courier New", 9, "bold"))

        for r in range(rows):
            y = start_y + r * cell_h + cell_h // 2
            c.create_text(ML - 14, y, text=f"F{r}", fill=CYAN,
                          font=("Courier New", 9))

        font_sz = max(9, min(16, cell_h // 2))
        for r in range(rows):
            for col in range(cols):
                x1 = start_x + col * cell_w
                y1 = start_y + r * cell_h
                x2 = x1 + cell_w - 2
                y2 = y1 + cell_h - 2
                ch = grid[r][col]
                is_pad = (ch == "_")
                clr = _COL_COLORS[col % len(_COL_COLORS)]
                fill   = SURFACE if is_pad else clr
                tcolor = SUBTEXT if is_pad else CRUST
                c.create_rectangle(x1, y1, x2, y2, fill=fill, outline=BG, width=2)
                c.create_text((x1+x2)//2, (y1+y2)//2, text=ch,
                              fill=tcolor, font=("Courier New", font_sz, "bold"))

        by = start_y + rows * cell_h + 6
        if by + 16 < H:
            for col in range(cols):
                x = start_x + col * cell_w + cell_w // 2
                clr = _COL_COLORS[col % len(_COL_COLORS)]
                col_str = "".join(grid[r][col] for r in range(rows)).replace("_", "·")
                c.create_text(x, by + 9, text=col_str, fill=clr,
                              font=("Courier New", max(8, font_sz - 2)))

        c.create_text(W - 8, H - 8,
                      text="← escritura por filas   ↓ lectura por columnas →",
                      fill=SUBTEXT, font=("Helvetica", 8), anchor="e")


# ══════════════════════════════════════════════════════════════════════════════
# MODULO 2 — Clases de Equivalencia
# ══════════════════════════════════════════════════════════════════════════════
class ClasesScreen(Screen):
    def __init__(self, parent):
        super().__init__(parent)
        self._header("Clases de Equivalencia en Z_n",
                     "Aritmética modular · conjunto completo de restos")
        panel = self._input_panel()
        self._n   = tk.IntVar(value=7)
        self._r   = tk.IntVar(value=2)
        self._cnt = tk.IntVar(value=12)
        _row(panel, 0, "Módulo n:", _spin(panel, self._n, 2, 36, 5))
        _row(panel, 1, "Resto r:", _spin(panel, self._r, 0, 99, 5))
        _row(panel, 2, "Cantidad de términos:", _spin(panel, self._cnt, 4, 30, 5))
        bf = tk.Frame(panel, bg=CARD)
        bf.grid(row=3, column=1, sticky="w", pady=(10, 0))
        _action_btn(bf, "Ver clase [r]", self._single).pack(side=tk.LEFT, padx=(0, 10))
        _action_btn(bf, "Todas las clases", self._all, bg=SURFACE, fg=TEXT).pack(side=tk.LEFT)
        self._canvas = self._canvas_area(
            230, "  ▸ Reloj modular Z_n — puntos resaltados pertenecen a la clase [r]")
        self._canvas.bind("<Configure>", lambda e: self._redraw())
        self._clock_data = None
        self._out = self._output()

    def _single(self):
        n, r, cnt = self._n.get(), self._r.get(), self._cnt.get()
        r = r % n
        elems = equivalence_class(r, n, cnt)
        self._clock_data = (n, r)
        self.after(60, self._redraw)

        o = self._out; o.clear()
        o.hdr(f"CLASE DE EQUIVALENCIA  [{r}]  en Z_{n}")
        o.wl(f"  Definición: [a]_n = {{ a + k·n | k ∈ ℤ }}\n", "subtext")
        o.w(f"  [{r}]_Z{n}  =  ", "bold")
        o.wl(f"{{ ..., {elems[0]-n}, {r}, {r+n}, {r+2*n}, ... }}", "cyan")
        o.wl()
        o.sep()
        o.wl(f"  Primeros {cnt} elementos positivos:\n", "bold")
        line = "  "
        for i, e in enumerate(elems):
            line += f"{e:>6}"
            if (i + 1) % 10 == 0:
                o.wl(line, "yellow"); line = "  "
        if line.strip():
            o.wl(line, "yellow")
        o.sep()
        o.wl(f"  Verificación — todos deben cumplir x mod {n} = {r}:\n", "bold")
        for e in elems[:6]:
            ok = e % n == r
            o.wl(f"    {'✓' if ok else '✗'}  {e} mod {n} = {e % n}", "green" if ok else "red")
        o.done()

    def _all(self):
        n   = self._n.get()
        cnt = self._cnt.get()
        classes = all_classes(n)
        self._clock_data = (n, self._r.get() % n)
        self.after(60, self._redraw)

        o = self._out; o.clear()
        o.hdr(f"TODAS LAS CLASES DE EQUIVALENCIA EN Z_{n}")
        o.wl(f"  Z_{n} tiene exactamente {n} clases — partición completa de ℤ\n", "subtext")
        o.sep()
        for r in range(n):
            elems_str = ", ".join(str(e) for e in classes[r][:cnt])
            o.w(f"  [{r:>2}]_Z{n}  =  ", "ba")
            o.wl(f"{{ {elems_str}, ... }}", "yellow")
        o.sep()
        o.wl(f"  CCR (Conj. Completo de Restos): {{ 0, 1, ..., {n-1} }}", "cyan")
        o.done()

    def _redraw(self):
        if self._clock_data is None:
            return
        n, r = self._clock_data
        cv = self._canvas
        cv.delete("all")
        W = cv.winfo_width()
        H = cv.winfo_height()
        if W < 20 or H < 20:
            return

        cx = W // 2
        cy = H // 2
        radius = min(cx - 40, cy - 30)
        if radius < 20:
            return

        cv.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                       outline=SURFACE, width=1, dash=(3, 4))

        dot_r_active = max(14, radius // 5)
        dot_r_idle   = max(10, radius // 7)

        for i in range(n):
            angle = math.pi / 2 - 2 * math.pi * i / n
            x = cx + radius * math.cos(angle)
            y = cy - radius * math.sin(angle)
            in_class = (i % n == r % n)
            dr = dot_r_active if in_class else dot_r_idle
            fill    = ACCENT if in_class else SURFACE
            outline = CYAN   if in_class else SUBTEXT
            cv.create_oval(x - dr, y - dr, x + dr, y + dr,
                           fill=fill, outline=outline, width=2)
            tcolor = CRUST if in_class else TEXT
            tfont  = ("Courier New", max(8, dot_r_active - 4), "bold") if in_class \
                     else ("Courier New", max(7, dot_r_idle - 3))
            cv.create_text(x, y, text=str(i), fill=tcolor, font=tfont)
            if in_class:
                cv.create_line(cx, cy, x, y, fill=ACCENT, width=1, dash=(2, 6))

        cv.create_text(cx, cy, text=f"Z{n}\n[{r}]",
                       fill=ACCENT, font=("Helvetica", 12, "bold"), justify=tk.CENTER)

        cv.create_oval(W - 105, H - 18, W - 95, H - 8, fill=ACCENT, outline="")
        cv.create_text(W - 88, H - 13, text=f"clase [{r}]", fill=SUBTEXT,
                       font=("Helvetica", 9), anchor="w")
        cv.create_oval(W - 38, H - 18, W - 28, H - 8, fill=SURFACE, outline=SUBTEXT)
        cv.create_text(W - 21, H - 13, text="otros", fill=SUBTEXT,
                       font=("Helvetica", 9), anchor="w")


# ══════════════════════════════════════════════════════════════════════════════
# MODULO 3 — Propiedades en Z_n
# ══════════════════════════════════════════════════════════════════════════════
class PropiedadesScreen(Screen):
    def __init__(self, parent):
        super().__init__(parent)
        self._header("Propiedades Algebraicas en Z_n",
                     "Conmutativa · Asociativa · Distributiva")
        panel = self._input_panel()
        self._a = tk.IntVar(value=5)
        self._b = tk.IntVar(value=8)
        self._c = tk.IntVar(value=3)
        self._n = tk.IntVar(value=7)
        _row(panel, 0, "a:", _spin(panel, self._a, 0, 999, 7))
        _row(panel, 1, "b:", _spin(panel, self._b, 0, 999, 7))
        _row(panel, 2, "c:", _spin(panel, self._c, 0, 999, 7))
        _row(panel, 3, "n (módulo):", _spin(panel, self._n, 2, 999, 7))
        _action_btn(panel, "Verificar las 3 propiedades", self._run).grid(
            row=4, column=1, sticky="w", pady=(10, 0))
        self._canvas = self._canvas_area(
            220, "  ▸ Verificación visual — izquierda = derecha de cada ecuación")
        self._canvas.bind("<Configure>", lambda e: self._redraw())
        self._prop_data = None
        self._out = self._output()

    def _run(self):
        a, b, c, n = self._a.get(), self._b.get(), self._c.get(), self._n.get()
        ok_ca, ok_cm, la, ra, lm, rm         = check_commutative(a, b, n)
        ok_aa, ok_am, laa, raa, lam, ram     = check_associative(a, b, c, n)
        ok_d,  ld,  rd                       = check_distributive(a, b, c, n)

        self._prop_data = [
            ("① Com. suma",  f"({a}+{b})%{n}", la, f"({b}+{a})%{n}", ra, ok_ca),
            ("② Com. prod.", f"({a}·{b})%{n}", lm, f"({b}·{a})%{n}", rm, ok_cm),
            ("③ Asoc. suma", f"(({a}+{b})+{c})%{n}", laa, f"({a}+({b}+{c}))%{n}", raa, ok_aa),
            ("④ Asoc. prod.", f"(({a}·{b})·{c})%{n}", lam, f"({a}·({b}·{c}))%{n}", ram, ok_am),
            ("⑤ Distrib.",   f"{a}·({b}+{c})%{n}", ld, f"({a}·{b}+{a}·{c})%{n}", rd, ok_d),
        ]
        self.after(60, self._redraw)

        o = self._out; o.clear()
        o.hdr(f"PROPIEDADES ALGEBRAICAS EN Z_{n}   (a={a}, b={b}, c={c})")

        def prop_row(ok, expr):
            o.w(f"    {expr}  ", "yellow")
            o.wl("✓" if ok else "✗", "bg" if ok else "br")

        o.wl("  ① CONMUTATIVA\n", "bc")
        o.wl("     Suma :  (a + b) ≡ (b + a)  (mod n)", "subtext")
        prop_row(ok_ca, f"({a}+{b}) mod {n} = {la}  =?=  ({b}+{a}) mod {n} = {ra}")
        o.wl("     Prod.:  (a · b) ≡ (b · a)  (mod n)", "subtext")
        prop_row(ok_cm, f"({a}·{b}) mod {n} = {lm}  =?=  ({b}·{a}) mod {n} = {rm}")
        o.sep()
        o.wl("  ② ASOCIATIVA\n", "bc")
        o.wl("     Suma :  ((a+b)+c) ≡ (a+(b+c))  (mod n)", "subtext")
        prop_row(ok_aa, f"(({a}+{b})+{c}) mod {n} = {laa}  =?=  ({a}+({b}+{c})) mod {n} = {raa}")
        o.wl("     Prod.:  ((a·b)·c) ≡ (a·(b·c))  (mod n)", "subtext")
        prop_row(ok_am, f"(({a}·{b})·{c}) mod {n} = {lam}  =?=  ({a}·({b}·{c})) mod {n} = {ram}")
        o.sep()
        o.wl("  ③ DISTRIBUTIVA\n", "bc")
        o.wl("     a·(b+c) ≡ a·b + a·c  (mod n)", "subtext")
        prop_row(ok_d, f"{a}·({b}+{c}) mod {n} = {ld}  =?=  ({a}·{b}+{a}·{c}) mod {n} = {rd}")
        o.sep()
        all_ok = ok_ca and ok_cm and ok_aa and ok_am and ok_d
        o.w("  RESULTADO: ", "bold")
        if all_ok:
            o.wl(f"Todas las propiedades se verifican en Z_{n} ✓", "bg")
        else:
            o.wl("Alguna propiedad no se verifica (revisar parámetros)", "br")
        o.done()

    def _redraw(self):
        if self._prop_data is None:
            return
        cv = self._canvas
        cv.delete("all")
        W = cv.winfo_width()
        H = cv.winfo_height()
        if W < 20 or H < 20:
            return

        rows = self._prop_data
        n_rows = len(rows)
        row_h = (H - 8) // n_rows
        box_w = min(200, (W - 300) // 2)
        eq_x  = W // 2
        lbox_x2 = eq_x - 28
        lbox_x1 = lbox_x2 - box_w
        rbox_x1 = eq_x + 28
        rbox_x2 = rbox_x1 + box_w

        for i, (label, lexpr, lval, rexpr, rval, ok) in enumerate(rows):
            y_center = 4 + i * row_h + row_h // 2
            y1 = y_center - row_h // 2 + 2
            y2 = y_center + row_h // 2 - 2
            fill = GREEN if ok else RED

            cv.create_rectangle(lbox_x1, y1, lbox_x2, y2,
                                 fill=SURFACE, outline=fill, width=2)
            cv.create_text((lbox_x1 + lbox_x2) // 2, y_center - 9,
                           text=lexpr, fill=SUBTEXT, font=("Courier New", 10))
            cv.create_text((lbox_x1 + lbox_x2) // 2, y_center + 9,
                           text=str(lval), fill=YELLOW,
                           font=("Courier New", 15, "bold"))

            sym = "=" if ok else "≠"
            cv.create_text(eq_x, y_center, text=sym, fill=fill,
                           font=("Helvetica", 18, "bold"))

            cv.create_rectangle(rbox_x1, y1, rbox_x2, y2,
                                 fill=SURFACE, outline=fill, width=2)
            cv.create_text((rbox_x1 + rbox_x2) // 2, y_center - 9,
                           text=rexpr, fill=SUBTEXT, font=("Courier New", 10))
            cv.create_text((rbox_x1 + rbox_x2) // 2, y_center + 9,
                           text=str(rval), fill=YELLOW,
                           font=("Courier New", 15, "bold"))

            cv.create_text(rbox_x2 + 22, y_center, text="✓" if ok else "✗",
                           fill=fill, font=("Helvetica", 18, "bold"))
            cv.create_text(lbox_x1 - 10, y_center, text=label, fill=CYAN,
                           font=("Helvetica", 11), anchor="e")


# ══════════════════════════════════════════════════════════════════════════════
# MODULO 4 — Reducibilidad Modular
# ══════════════════════════════════════════════════════════════════════════════
class ReducibilidadScreen(Screen):
    def __init__(self, parent):
        super().__init__(parent)
        self._header("Reducibilidad Modular",
                     "Suma/producto paso a paso · acumulador siempre en [0, n-1]")
        panel = self._input_panel()
        self._nums = tk.StringVar(value="47, 83, 29, 61, 55")
        self._n    = tk.IntVar(value=17)
        self._op   = tk.StringVar(value="suma")
        _row(panel, 0, "Números (coma):", _entry(panel, self._nums, 42))
        _row(panel, 1, "Módulo n:", _spin(panel, self._n, 2, 9999, 7))
        rf = tk.Frame(panel, bg=CARD)
        rf.grid(row=2, column=1, sticky="w", pady=4)
        for val, txt in [("suma", "Suma"), ("producto", "Producto")]:
            tk.Radiobutton(rf, text=txt, variable=self._op, value=val,
                           bg=CARD, fg=TEXT, selectcolor=SURFACE,
                           activebackground=CARD, font=SANS).pack(side=tk.LEFT, padx=(0, 14))
        _action_btn(panel, "Calcular paso a paso", self._run).grid(
            row=3, column=1, sticky="w", pady=(10, 0))
        self._canvas = self._canvas_area(
            200, "  ▸ Gráfico de barras — acumulador por cada paso · línea roja = módulo n")
        self._canvas.bind("<Configure>", lambda e: self._redraw())
        self._bar_data = None
        self._out = self._output()

    def _run(self):
        try:
            raw   = self._nums.get().replace(";", ",")
            parts = [p.strip() for p in raw.split(",") if p.strip()]
            nums  = [int(p) for p in parts]
        except ValueError:
            messagebox.showerror("Error", "Ingrese números enteros separados por comas.")
            return
        if not nums:
            messagebox.showerror("Error", "La lista no puede estar vacía.")
            return
        n  = self._n.get()
        op = self._op.get()
        if op == "suma":
            result, steps = compute_sum_steps(nums, n)
            sym = "+"
        else:
            result, steps = compute_product_steps(nums, n)
            sym = "×"

        self._bar_data = (steps, n, sym, op)
        self.after(60, self._redraw)

        o = self._out; o.clear()
        o.hdr(f"REDUCIBILIDAD MODULAR — {op.upper()} en Z_{n}")
        o.wl(f"  Propiedad: (a {sym} b) mod n = ((a mod n) {sym} (b mod n)) mod n", "subtext")
        o.wl(f"  Números: {nums}", "cyan")
        o.wl()
        o.sep()
        o.wl("  Reducción paso a paso (acumulador siempre en [0, n-1]):\n", "bold")
        o.wl(f"  {'Paso':>4}  {'Acum. ant.':>12}  {'Op':>2}  {'Valor':>8}  "
             f"{'Bruto':>14}  {'mod n':>6}  →  {'Nuevo acum.':>11}", "cyan")
        o.wl("  " + "─" * 70, "subtext")
        for i, (acc_b, val, raw_v, new_acc) in enumerate(steps):
            o.wl(f"  {i+1:>4}  {acc_b:>12}  {sym}   {val:>8}  "
                 f"{raw_v:>14}  mod {n}  →  {new_acc:>11}", "yellow")
        o.sep()
        o.w("  Resultado final: ", "bold"); o.wl(str(result), "bg")
        if op == "suma":
            direct = sum(nums) % n
        else:
            direct = 1
            for x in nums:
                direct *= x
            direct %= n
        o.wl(f"  Verificación directa: {result} == {direct} {'✓' if result == direct else '✗'}",
             "green" if result == direct else "red")
        o.done()

    def _redraw(self):
        if self._bar_data is None:
            return
        steps, n, sym, op = self._bar_data
        cv = self._canvas
        cv.delete("all")
        W = cv.winfo_width()
        H = cv.winfo_height()
        if W < 20 or H < 20 or not steps:
            return

        ML, MR, MT, MB = 46, 16, 18, 36
        plot_w = W - ML - MR
        plot_h = H - MT - MB
        n_steps = len(steps)
        gap   = max(2, plot_w // (n_steps * 8))
        bar_w = max(6, (plot_w - gap * (n_steps + 1)) // n_steps)

        cv.create_line(ML, MT, ML, MT + plot_h, fill=SUBTEXT, width=1)
        cv.create_line(ML, MT + plot_h, ML + plot_w, MT + plot_h, fill=SUBTEXT, width=1)
        cv.create_text(ML - 6, MT, text=str(n), fill=RED, font=("Courier New", 12), anchor="e")
        cv.create_line(ML, MT, ML + plot_w, MT, fill=RED, dash=(4, 3), width=1)
        cv.create_text(ML + plot_w + 4, MT, text="n", fill=RED, font=("Courier New", 12), anchor="w")
        cv.create_text(ML - 6, MT + plot_h, text="0", fill=SUBTEXT,
                       font=("Courier New", 12), anchor="e")

        for i, (acc_b, val, raw_v, new_acc) in enumerate(steps):
            x_left   = ML + gap + i * (bar_w + gap)
            x_center = x_left + bar_w // 2
            bar_h = int(new_acc / n * plot_h) if n > 0 else 0
            y_top = MT + plot_h - bar_h
            y_bot = MT + plot_h
            intensity = new_acc / n if n > 0 else 0
            fill = ACCENT if intensity < 0.5 else (YELLOW if intensity < 0.85 else RED)
            cv.create_rectangle(x_left, y_top, x_left + bar_w, y_bot,
                                 fill=fill, outline=BG, width=1)
            cv.create_text(x_center, y_top - 10, text=str(new_acc), fill=YELLOW,
                           font=("Courier New", min(18, max(10, bar_w // 3))))
            cv.create_text(x_center, MT + plot_h + 12, text=f"#{i+1}",
                           fill=SUBTEXT, font=("Courier New", 11))
            cv.create_text(x_center, MT + plot_h + 26,
                           text=f"{sym}{val}", fill=CYAN, font=("Courier New", 10))

        cv.create_text(W // 2, H - 4,
                       text=f"Acumulador por paso  ({op} mod {n})",
                       fill=SUBTEXT, font=("Helvetica", 11))


# ══════════════════════════════════════════════════════════════════════════════
# MODULO 5 — Restos Negativos
# ══════════════════════════════════════════════════════════════════════════════
class RestosScreen(Screen):
    def __init__(self, parent):
        super().__init__(parent)
        self._header("Restos Negativos",
                     "Congruencias negativas → CCR  [0, n-1]")
        panel = self._input_panel()
        self._a = tk.StringVar(value="-13")
        self._n = tk.IntVar(value=7)
        _row(panel, 0, "a (puede ser negativo):", _entry(panel, self._a, 14))
        _row(panel, 1, "n (módulo):", _spin(panel, self._n, 2, 999, 6))
        bf = tk.Frame(panel, bg=CARD)
        bf.grid(row=2, column=1, sticky="w", pady=(10, 0))
        _action_btn(bf, "Calcular", self._run).pack(side=tk.LEFT, padx=(0, 10))
        _action_btn(bf, "Tabla de ejemplos", self._batch, bg=SURFACE, fg=TEXT).pack(side=tk.LEFT)
        self._canvas = self._canvas_area(
            220, "  ▸ Línea numérica — rojo=a · verde=resultado en CCR · flecha=salto +k·n")
        self._canvas.bind("<Configure>", lambda e: self._redraw())
        self._line_data = None
        self._out = self._output()

    def _run(self):
        try:
            a = int(self._a.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Ingrese un número entero (puede ser negativo).")
            return
        n = self._n.get()
        result, steps = steps_negative_remainder(a, n)
        self._line_data = (a, n, result)
        self.after(60, self._redraw)

        o = self._out; o.clear()
        o.hdr(f"RESTOS NEGATIVOS — {a} mod {n}")
        o.wl(f"  Calcular: {a} mod {n}  "
             f"(a {'negativo' if a < 0 else 'positivo'})\n", "subtext")
        o.sep()
        for label, detail in steps:
            o.w(f"  {label:30s}: ", "cyan"); o.wl(detail, "yellow")
        o.sep()
        o.w("  Resultado CCR     : ", "bold"); o.wl(str(result), "bg")
        in_ccr = 0 <= result < n
        o.wl(f"  Verificación rango: 0 ≤ {result} < {n}  → "
             f"{'válido ✓' if in_ccr else 'inválido ✗'}", "green" if in_ccr else "red")
        o.wl()
        o.wl(f"  Notación: {a} ≡ {result} (mod {n})", "cyan")
        o.wl("  Python % siempre retorna resultado ≥ 0 para n > 0.", "subtext")
        o.done()

    def _batch(self):
        n = self._n.get()
        vals = [-1, -(n // 2 + 1), -n, -(n + 3), -(2 * n), -(3 * n + 1), 0, 1, n // 2, n, n + 3]
        o = self._out; o.clear()
        o.hdr(f"TABLA DE RESTOS NEGATIVOS EN Z_{n}")
        o.wl(f"  {'a':>8}  {'a mod n':>8}  {'En CCR [0,{n-1}]':>16}", "cyan")
        o.wl("  " + "─" * 38, "subtext")
        for a in vals:
            r = a % n
            ok = 0 <= r < n
            o.wl(f"  {a:>8}  {r:>8}  {'sí ✓' if ok else 'no ✗':>16}", "yellow")
        o.sep()
        o.wl(f"  Propiedad: a mod n ∈ [0, n-1] siempre  (Python garantiza ≥ 0)", "subtext")
        o.done()

    def _redraw(self):
        if self._line_data is None:
            return
        a, n, result = self._line_data
        cv = self._canvas
        cv.delete("all")
        W = cv.winfo_width()
        H = cv.winfo_height()
        if W < 20 or H < 20:
            return

        cy = H // 2 + 18
        ML = 52
        MR = 52
        line_w = W - ML - MR

        lo = min(a, 0) - max(n, 1)
        hi = max(result + n, n * 2, 1)
        span = hi - lo
        if span == 0:
            span = 1
        scale = line_w / span

        def to_x(v):
            return ML + (v - lo) * scale

        cv.create_line(ML, cy, W - MR, cy, fill=SUBTEXT, width=2)
        cv.create_polygon(W - MR, cy, W - MR - 10, cy - 5, W - MR - 10, cy + 5,
                          fill=SUBTEXT, outline="")

        step = max(1, round(span / 14))
        for v in range(int(math.floor(lo)), int(math.ceil(hi)) + 1, step):
            x = to_x(v)
            if ML <= x <= W - MR:
                cv.create_line(x, cy - 6, x, cy + 6, fill=SURFACE, width=1)
                cv.create_text(x, cy + 20, text=str(v), fill=SUBTEXT,
                               font=("Courier New", 11))

        x0 = to_x(0)
        xn_1 = to_x(n - 1)
        if xn_1 > x0:
            cv.create_rectangle(x0, cy - 18, xn_1 + 11, cy + 18,
                                 fill=SURFACE, outline=CYAN, width=2)
            cv.create_text((x0 + xn_1) / 2, cy - 34,
                           text=f"CCR [0, {n-1}]", fill=CYAN,
                           font=("Courier New", 12, "bold"))

        xa = to_x(a)
        cv.create_oval(xa - 13, cy - 13, xa + 13, cy + 13, fill=RED, outline="")
        cv.create_text(xa, cy, text=str(a), fill=CRUST, font=("Courier New", 11, "bold"))
        cv.create_text(xa, cy - 52, text=f"a={a}", fill=RED,
                       font=("Courier New", 12, "bold"))

        xr = to_x(result)
        if abs(xr - xa) > 2:
            arr_y = cy - 58
            cv.create_line(xa, arr_y, xr, arr_y, fill=YELLOW, arrow=tk.LAST, width=2)
            if a < 0:
                k = math.ceil(-a / n)
                cv.create_text((xa + xr) / 2, arr_y - 14,
                               text=f"+{k}×{n} = +{k*n}",
                               fill=YELLOW, font=("Courier New", 12))

        cv.create_oval(xr - 13, cy - 13, xr + 13, cy + 13, fill=GREEN, outline="")
        cv.create_text(xr, cy, text=str(result), fill=CRUST,
                       font=("Courier New", 11, "bold"))
        cv.create_text(xr, cy + 36, text=f"≡ {result}", fill=GREEN,
                       font=("Courier New", 12, "bold"))


# ══════════════════════════════════════════════════════════════════════════════
# MODULO 6 — Vernam + Baudot
# ══════════════════════════════════════════════════════════════════════════════
class VernamScreen(Screen):
    def __init__(self, parent):
        super().__init__(parent)
        self._header("Cifrador de Vernam + Código Baudot",
                     "One-Time Pad · XOR bit a bit · Baudot ITA-1 (5 bits/símbolo)")
        panel = self._input_panel()
        self._msg = tk.StringVar(value="HOLA")
        _row(panel, 0, "Mensaje (A–Z, espacio):", _entry(panel, self._msg, 36))
        bf = tk.Frame(panel, bg=CARD)
        bf.grid(row=1, column=1, sticky="w", pady=(10, 0))
        _action_btn(bf, "Cifrar", self._run).pack(side=tk.LEFT, padx=(0, 10))
        _action_btn(bf, "Tabla Baudot", self._baudot, bg=SURFACE, fg=TEXT).pack(side=tk.LEFT)
        self._canvas = self._canvas_area(
            238, "  ▸ Bloques de bits — azul=Mensaje · verde=Clave OTP · amarillo=Cifrado (⊕ XOR)")
        self._canvas.bind("<Configure>", lambda e: self._redraw())
        self._bit_data = None
        self._out = self._output()

    def _baudot(self):
        self._bit_data = None
        self._canvas.delete("all")
        o = self._out; o.clear()
        o.hdr("TABLA BAUDOT ITA-1 (Letters Shift)")
        o.wl("  5 bits/símbolo → 32 códigos  |  hoyo=1, sin hoyo=0\n", "subtext")
        o.wl(f"  {'Cód':>4}  {'Bits':>12}  Char", "cyan")
        o.wl("  " + "─" * 28, "subtext")
        for code in range(32):
            ch   = BAUDOT_TABLE[code]
            bits = " ".join(str(b) for b in code_to_bits(code))
            disp = ch if ch not in ("·", "\n") else ("·" if ch == "·" else r"\n")
            o.wl(f"  {code:>4}  {bits:>12}  {disp}", "yellow")
        o.done()

    def _run(self):
        msg = self._msg.get().strip()
        if not msg:
            messagebox.showwarning("Vacío", "Ingrese un mensaje.")
            return
        valid = [ch for ch in msg.upper() if ch in CHAR_TO_BAUDOT]
        if not valid:
            messagebox.showerror("Error", "Sin caracteres Baudot válidos (A–Z o espacio).")
            return

        msg_codes = message_to_codes("".join(valid))
        n_bits    = len(msg_codes) * 5
        key       = generate_key(n_bits)

        enc_steps    = vernam_steps(msg_codes, key)
        cipher_codes = [s[4] for s in enc_steps]
        dec_steps    = vernam_steps(cipher_codes, key)
        dec_codes    = [s[4] for s in dec_steps]
        decrypted    = "".join(code_to_display(c) for c in dec_codes
                               if code_to_display(c) not in ("·", "\n"))

        self._bit_data = (enc_steps, valid)
        self.after(60, self._redraw)

        o = self._out; o.clear()
        o.hdr("CIFRADOR VERNAM + BAUDOT — One-Time Pad")
        o.wl(f"  Mensaje válido : {''.join(valid)}  ({len(valid)} chars, {n_bits} bits)", "cyan")
        o.wl(f"  Clave OTP      : {' '.join(str(b) for b in key)}\n", "yellow")

        hdr_row = f"  {'Ch':>3}  {'Cód':>4}  {'M (5 bits)':>12}  {'K (5 bits)':>12}  {'C=M⊕K':>12}  {'CódC':>5}  Disp"

        o.sep()
        o.wl("  CIFRADO: M ⊕ K\n", "bold")
        o.wl(hdr_row, "cyan"); o.wl("  " + "─" * 65, "subtext")
        for (mc, mb, kb, cb, cc), ch in zip(enc_steps, valid):
            mb_s = " ".join(str(b) for b in mb)
            kb_s = " ".join(str(b) for b in kb)
            cb_s = " ".join(str(b) for b in cb)
            d    = code_to_display(cc); ds = d if d not in ("·", "\n") else "·"
            o.wl(f"  {ch:>3}  {mc:>4}  {mb_s:>12}  {kb_s:>12}  {cb_s:>12}  {cc:>5}  {ds}", "yellow")

        o.wl(f"\n  Texto cifrado (códigos): {cipher_codes}", "ba")

        cipher_disp = [code_to_display(c) for c in cipher_codes]
        o.sep()
        o.wl("  DESCIFRADO: C ⊕ K  (mismo algoritmo — XOR involutivo)\n", "bold")
        o.wl(hdr_row, "cyan"); o.wl("  " + "─" * 65, "subtext")
        for (mc, mb, kb, cb, cc), ch in zip(dec_steps, cipher_disp):
            mb_s = " ".join(str(b) for b in mb)
            kb_s = " ".join(str(b) for b in kb)
            cb_s = " ".join(str(b) for b in cb)
            d    = code_to_display(cc); ds = d if d not in ("·", "\n") else "·"
            c_ds = ch if ch not in ("·", "\n") else "·"
            o.wl(f"  {c_ds:>3}  {mc:>4}  {mb_s:>12}  {kb_s:>12}  {cb_s:>12}  {cc:>5}  {ds}", "yellow")

        ok = dec_codes == msg_codes
        o.sep()
        o.w("  Original   : ", "bold"); o.wl("".join(valid), "yellow")
        o.w("  Descifrado : ", "bold"); o.wl(decrypted, "green" if ok else "red")
        o.w(f"  {'✓' if ok else '✗'} Roundtrip  : ", "bg" if ok else "br")
        o.wl("correcto (XOR involutivo)" if ok else "error", "bg" if ok else "br")

        if enc_steps:
            mc, mb, kb, cb, cc = enc_steps[0]
            re_xor = [x ^ y for x, y in zip(cb, kb)]
            o.sep()
            o.wl(f"  Propiedad involutiva — '{valid[0]}':\n", "bold")
            o.wl(f"  M       = {' '.join(str(b) for b in mb)}  (código {mc})", "yellow")
            o.wl(f"  K       = {' '.join(str(b) for b in kb)}", "cyan")
            o.wl(f"  M ⊕ K  = {' '.join(str(b) for b in cb)}  (cifrado, código {cc})", "yellow")
            o.wl(f"  C ⊕ K  = {' '.join(str(b) for b in re_xor)}  → código {mc} = M original  ✓", "bg")
        o.done()

    def _redraw(self):
        if self._bit_data is None:
            return
        enc_steps, valid = self._bit_data
        cv = self._canvas
        cv.delete("all")
        W = cv.winfo_width()
        H = cv.winfo_height()
        if W < 20 or H < 20:
            return

        BITS       = 5
        CHAR_LBL_W = 24
        OP_W       = 20

        n_chars = min(len(enc_steps), 10)
        avail_h = H - 36
        row_h   = max(18, min(36, avail_h // max(n_chars, 1)))
        cell_w  = max(14, min(28, (W - CHAR_LBL_W - 2 * OP_W - 90) // (BITS * 3)))
        group_w = BITS * cell_w

        start_x = CHAR_LBL_W + 10
        start_y = 28

        hx_m = start_x + group_w // 2
        hx_k = start_x + group_w + OP_W + group_w // 2
        hx_c = start_x + 2 * group_w + 2 * OP_W + group_w // 2
        cv.create_text(hx_m, 14, text="Mensaje (M)", fill=BLUE,
                       font=("Courier New", 12, "bold"))
        cv.create_text(hx_k, 14, text="Clave OTP (K)", fill=GREEN,
                       font=("Courier New", 12, "bold"))
        cv.create_text(hx_c, 14, text="Cifrado C = M⊕K", fill=YELLOW,
                       font=("Courier New", 12, "bold"))

        bfont = ("Courier New", max(7, row_h // 2 - 2))

        for i, (mc, mb, kb, cb, cc) in enumerate(enc_steps[:n_chars]):
            ry = start_y + i * row_h
            ch = valid[i]

            cv.create_text(CHAR_LBL_W // 2, ry + row_h // 2,
                           text=ch, fill=TEXT,
                           font=("Courier New", max(9, row_h // 2 - 1), "bold"))

            # M bits — blue
            for bi, bit in enumerate(mb):
                bx1 = start_x + bi * cell_w
                bx2 = bx1 + cell_w - 1
                by1, by2 = ry, ry + row_h - 1
                cv.create_rectangle(bx1, by1, bx2, by2,
                                     fill=BLUE if bit else SURFACE, outline=BG, width=1)
                cv.create_text((bx1+bx2)//2, (by1+by2)//2, text=str(bit),
                               fill=CRUST if bit else SUBTEXT, font=bfont)

            ox1 = start_x + group_w + OP_W // 2
            cv.create_text(ox1, ry + row_h // 2, text="⊕", fill=ACCENT,
                           font=("Helvetica", max(10, row_h // 2)))

            # K bits — green
            x2 = start_x + group_w + OP_W
            for bi, bit in enumerate(kb):
                bx1 = x2 + bi * cell_w
                bx2 = bx1 + cell_w - 1
                by1, by2 = ry, ry + row_h - 1
                cv.create_rectangle(bx1, by1, bx2, by2,
                                     fill=GREEN if bit else SURFACE, outline=BG, width=1)
                cv.create_text((bx1+bx2)//2, (by1+by2)//2, text=str(bit),
                               fill=CRUST if bit else SUBTEXT, font=bfont)

            ox2 = x2 + group_w + OP_W // 2
            cv.create_text(ox2, ry + row_h // 2, text="=", fill=ACCENT,
                           font=("Helvetica", max(10, row_h // 2)))

            # C bits — yellow
            x3 = x2 + group_w + OP_W
            for bi, bit in enumerate(cb):
                bx1 = x3 + bi * cell_w
                bx2 = bx1 + cell_w - 1
                by1, by2 = ry, ry + row_h - 1
                cv.create_rectangle(bx1, by1, bx2, by2,
                                     fill=YELLOW if bit else SURFACE, outline=BG, width=1)
                cv.create_text((bx1+bx2)//2, (by1+by2)//2, text=str(bit),
                               fill=CRUST if bit else SUBTEXT, font=bfont)

            end_x = x3 + group_w + 8
            cv.create_text(end_x, ry + row_h // 2,
                           text=f"{mc}→{cc}", fill=SUBTEXT,
                           font=("Courier New", 7), anchor="w")

        if len(enc_steps) > n_chars:
            cv.create_text(W // 2, H - 8,
                           text=f"(mostrando primeros {n_chars} de {len(enc_steps)} caracteres)",
                           fill=SUBTEXT, font=("Helvetica", 8))


# TESTS
class TestsScreen(Screen):
    def __init__(self, parent):
        super().__init__(parent)
        self._header("Suite de Pruebas Automatizadas",
                     "46 tests · 6 módulos · unittest (stdlib)")
        bf = tk.Frame(self, bg=BG)
        bf.pack(pady=(0, 14))
        _action_btn(bf, "  Ejecutar todos los tests  ", self._run).pack()
        self._out = self._output()

    def _run(self):
        base      = os.path.dirname(os.path.abspath(__file__))
        test_path = os.path.join(base, "tests", "test_suite.py")
        o = self._out; o.clear()
        o.hdr("SUITE DE PRUEBAS AUTOMATIZADAS")
        o.wl("  Ejecutando...\n", "subtext"); o.done(); self.update()

        result = subprocess.run(
            [sys.executable, test_path],
            capture_output=True, text=True
        )
        o.clear(); o.hdr("SUITE DE PRUEBAS AUTOMATIZADAS")
        combined = result.stdout + result.stderr
        for line in combined.splitlines():
            up = line.upper()
            if any(k in up for k in ("PASADOS", "OK", "✓")):
                o.wl("  " + line, "bg")
            elif any(k in up for k in ("FAIL", "ERROR", "✗")):
                o.wl("  " + line, "br")
            else:
                o.wl("  " + line)
        o.sep()
        if result.returncode == 0:
            o.wl("  ✓  Todos los tests pasaron.", "bg")
        else:
            o.wl("  ✗  Algunos tests fallaron — revisar la salida.", "br")
        o.done()


# MENU PRINCIPAL
class MenuScreen(tk.Frame):
    _MODULES = [
        ("1", "Escítala Lacedemonia",   "Transposición columnar · bastón lacedemonio",  "escitala"),
        ("2", "Clases de Equivalencia", "Z_n · CCR · partición de ℤ",                  "clases"),
        ("3", "Propiedades en Z_n",     "Conmutativa · asociativa · distributiva",      "propiedades"),
        ("4", "Reducibilidad",          "Suma/producto paso a paso sin desborde",       "reducibilidad"),
        ("5", "Restos Negativos",       "Congruencias negativas al CCR [0, n-1]",       "restos"),
        ("6", "Cifrador Vernam+Baudot", "XOR · One-Time Pad · Baudot ITA-1",            "vernam"),
    ]

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        tk.Label(self, text="CRIPTOGRAFÍA Y SEGURIDAD INFORMÁTICA",
                 font=("Helvetica", 20, "bold"), bg=BG, fg=ACCENT).pack(pady=(50, 6))
        tk.Label(self,
                 text="Python 3 · stdlib únicamente · visualizaciones Canvas interactivas",
                 font=SMALL, bg=BG, fg=SUBTEXT).pack(pady=(0, 40))

        grid = tk.Frame(self, bg=BG)
        grid.pack()
        for i, (num, title, sub, key) in enumerate(self._MODULES):
            card = tk.Frame(grid, bg=CARD, padx=24, pady=18, cursor="hand2")
            card.grid(row=i // 2, column=i % 2, padx=12, pady=10, sticky="nsew")
            grid.columnconfigure(i % 2, weight=1)
            tk.Label(card, text=f"[{num}]", font=HDR, bg=CARD, fg=ACCENT).pack(anchor="w")
            tk.Label(card, text=title,       font=HDR, bg=CARD, fg=TEXT).pack(anchor="w")
            tk.Label(card, text=sub,         font=SMALL, bg=CARD, fg=SUBTEXT).pack(anchor="w", pady=(3, 0))
            fn = lambda e, k=key: app.show(k)
            for w in [card] + card.winfo_children():
                w.bind("<Button-1>", fn)
                w.bind("<Enter>", lambda e, c=card: c.configure(bg=SURFACE))
                w.bind("<Leave>", lambda e, c=card: c.configure(bg=CARD))


# MAIN
class App(tk.Tk):
    _SCREEN_MAP = {
        "escitala":      EscitalaScreen,
        "clases":        ClasesScreen,
        "propiedades":   PropiedadesScreen,
        "reducibilidad": ReducibilidadScreen,
        "restos":        RestosScreen,
        "vernam":        VernamScreen,
        "tests":         TestsScreen,
    }
    _NAV = [
        ("1 · Escítala",         "escitala"),
        ("2 · Clases Equiv.",    "clases"),
        ("3 · Propiedades Z_n",  "propiedades"),
        ("4 · Reducibilidad",    "reducibilidad"),
        ("5 · Restos Negativos", "restos"),
        ("6 · Vernam + Baudot",  "vernam"),
        None,
        ("  Tests",              "tests"),
    ]

    def __init__(self):
        super().__init__()
        self.title("GRUPO B - Criptografía y Seguridad Informática")
        self.geometry("1340x860")
        self.configure(bg=BG)
        self.minsize(980, 680)
        self._screens: dict    = {}
        self._current          = None
        self._nav_labels: dict = {}
        self._active_key       = "menu"
        self._build_sidebar()
        self._content = tk.Frame(self, bg=BG)
        self._content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.show("menu")

    def _build_sidebar(self):
        sb = tk.Frame(self, bg=SIDEBAR, width=220)
        sb.pack(side=tk.LEFT, fill=tk.Y)
        sb.pack_propagate(False)

        tk.Label(sb, text="🔐", font=("Helvetica", 30), bg=SIDEBAR, fg=ACCENT).pack(pady=(26, 0))
        tk.Label(sb, text="Cripto &\nSeguridad", font=("Helvetica", 10, "bold"),
                 bg=SIDEBAR, fg=TEXT, justify=tk.CENTER).pack(pady=(4, 18))

        home = _nav_label(sb, "⌂  Inicio", lambda: self.show("menu"))
        self._nav_labels["menu"] = home
        tk.Frame(sb, bg=SURFACE, height=1).pack(fill=tk.X, padx=14, pady=8)

        for item in self._NAV:
            if item is None:
                tk.Frame(sb, bg=SURFACE, height=1).pack(fill=tk.X, padx=14, pady=8)
                continue
            label, key = item
            lbl = _nav_label(sb, label, lambda k=key: self.show(k))
            self._nav_labels[key] = lbl

        tk.Frame(sb, bg=SIDEBAR).pack(fill=tk.BOTH, expand=True)

        quit_lbl = tk.Label(sb, text="✕  Salir", bg=SIDEBAR, fg=SUBTEXT,
                            font=SANS, anchor="w", padx=16, pady=10, cursor="hand2")
        quit_lbl.pack(fill=tk.X, pady=(0, 10))
        quit_lbl.bind("<Button-1>", lambda e: self.destroy())
        quit_lbl.bind("<Enter>", lambda e: quit_lbl.configure(bg=RED, fg=BG))
        quit_lbl.bind("<Leave>", lambda e: quit_lbl.configure(bg=SIDEBAR, fg=SUBTEXT))

    def show(self, key):
        if lbl := self._nav_labels.get(self._active_key):
            lbl._active = False
            lbl.configure(bg=SIDEBAR, fg=SUBTEXT)
        self._active_key = key
        if lbl := self._nav_labels.get(key):
            lbl._active = True
            lbl.configure(bg=SURFACE, fg=ACCENT)

        if self._current:
            self._current.pack_forget()

        if key == "menu":
            if "menu" not in self._screens:
                self._screens["menu"] = MenuScreen(self._content, self)
        elif key not in self._screens:
            self._screens[key] = self._SCREEN_MAP[key](self._content)

        self._screens[key].pack(fill=tk.BOTH, expand=True)
        self._current = self._screens[key]


if __name__ == "__main__":
    app = App()
    app.mainloop()
