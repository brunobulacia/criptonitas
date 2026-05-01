"""
Escítala Lacedemonia — Cifrador por transposición columnar.

Mecanismo:
  - cols = letras por vuelta (diámetro del bastón)
  - rows = número de vueltas (longitud del bastón)
  - El mensaje se escribe fila por fila en la grilla
  - El cifrado se lee columna por columna (simula leer a lo largo del bastón)
"""

import time
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.display import Color, print_title, print_separator, input_int, input_str, clear_screen

PAD = '_'


# ─── Lógica pura ────────────────────────────────────────────────────────────

def _pad(message, cols, rows):
    total = cols * rows
    msg = message.upper().replace(' ', '')
    if len(msg) >= total:
        return msg[:total]
    return msg + PAD * (total - len(msg))


def _build_grid(padded, cols, rows):
    return [[padded[r * cols + c] for c in range(cols)] for r in range(rows)]


def encrypt(message, cols, rows):
    padded = _pad(message, cols, rows)
    grid = _build_grid(padded, cols, rows)
    cipher = ''.join(grid[r][c] for c in range(cols) for r in range(rows))
    return cipher, grid, padded


def decrypt(cipher, cols, rows):
    total = cols * rows
    ct = (cipher + PAD * total)[:total]
    grid = [[PAD] * cols for _ in range(rows)]
    idx = 0
    for c in range(cols):
        for r in range(rows):
            grid[r][c] = ct[idx]
            idx += 1
    plain = ''.join(grid[r][c] for r in range(rows) for c in range(cols))
    return plain.rstrip(PAD), grid


# ─── Visualización ───────────────────────────────────────────────────────────

def _print_strip(text, label, highlight=None, color=Color.YELLOW):
    n = len(text)
    top = '  ┌' + '───┬' * (n - 1) + '───┐'
    bot = '  └' + '───┴' * (n - 1) + '───┘'
    idx = '   '
    mid = '  │'
    for i, ch in enumerate(text):
        if highlight and i in highlight:
            mid += f'{Color.BG_CYAN}{Color.BOLD} {ch} {Color.RESET}│'
        elif ch == PAD:
            mid += f'{Color.DIM} {ch} {Color.RESET}│'
        else:
            mid += f' {color}{ch}{Color.RESET} │'
        idx += f' {i % 10} '
    print(f'  {Color.BOLD}{label}{Color.RESET}')
    print(top)
    print(mid)
    print(bot)
    print(f'{Color.DIM}{idx}{Color.RESET}')


def _print_grid(grid, rows, cols, hi_col=None):
    # header
    hdr = '        '
    for c in range(cols):
        lbl = f' C{c+1} '
        if hi_col is not None and c == hi_col:
            hdr += f'{Color.BG_CYAN}{Color.BOLD}{lbl}{Color.RESET}'
        else:
            hdr += f'{Color.CYAN}{lbl}{Color.RESET}'
    print(hdr)
    print('      ┌' + '────┬' * (cols - 1) + '────┐')
    for r in range(rows):
        row_str = f'  {Color.CYAN}V{r+1}{Color.RESET}  │'
        for c in range(cols):
            ch = grid[r][c]
            if hi_col is not None and c == hi_col:
                row_str += f'{Color.BG_CYAN}{Color.BOLD} {ch}  {Color.RESET}│'
            elif ch == PAD:
                row_str += f'{Color.DIM} {ch}  {Color.RESET}│'
            else:
                row_str += f' {Color.YELLOW}{ch}{Color.RESET}  │'
        print(row_str)
        if r < rows - 1:
            print('      ├' + '────┼' * (cols - 1) + '────┤')
    print('      └' + '────┴' * (cols - 1) + '────┘')


def _grid_lines(rows):
    # header + top + data_rows + separators + bottom
    return 1 + 1 + rows + (rows - 1) + 1


def _animate_winding(padded, cols, rows):
    total = cols * rows
    grid = [[PAD] * cols for _ in range(rows)]

    for idx in range(total):
        r = idx // cols
        c = idx % cols
        grid[r][c] = padded[idx]

        clear_screen()
        print_title('ESCÍTALA — FASE 2: Enrollando mensaje en el bastón')
        print(f'  Colocando [{idx+1}/{total}]: '
              f'{Color.YELLOW}{padded[idx]}{Color.RESET} '
              f'→ vuelta {r+1}, posición {c+1}\n')
        _print_grid(grid, rows, cols, hi_col=c)
        time.sleep(0.12)

    time.sleep(0.4)
    input(f'\n  {Color.BOLD}[ENTER] para continuar...{Color.RESET}')
    return grid


def _animate_reading(grid, cols, rows):
    cipher = ''
    for c in range(cols):
        col_chars = ''.join(grid[r][c] for r in range(rows))
        cipher += col_chars

        clear_screen()
        print_title('ESCÍTALA — FASE 3: Leyendo columnas (generando cifrado)')
        print(f'  Columna {c+1} de {cols} → extrae: '
              f'{Color.YELLOW}{col_chars}{Color.RESET}\n')
        _print_grid(grid, rows, cols, hi_col=c)
        print(f'\n  {Color.GREEN}Cifrado acumulado:{Color.RESET} '
              f'{Color.BOLD}{cipher}{Color.RESET}')
        time.sleep(0.9)

    input(f'\n  {Color.BOLD}[ENTER] para continuar...{Color.RESET}')
    return cipher


def _show_diffusion(padded, cols, rows):
    total = cols * rows
    print(f'\n  {Color.BOLD}Mapa de difusión — posición original → posición en cifrado:{Color.RESET}')
    print(f'\n  {"Pos":>3}  {"Car":>3}  {"Fil":>3}  {"Col":>3}    {"Nueva pos":>9}  {"Δ":>6}')
    print(f'  {"───":>3}  {"───":>3}  {"───":>3}  {"───":>3}    {"─────────":>9}  {"──────":>6}')

    for orig in range(total):
        ch = padded[orig]
        r = orig // cols
        c = orig % cols
        new_pos = c * rows + r
        delta = new_pos - orig
        ch_d = ch if ch != PAD else '·'

        if delta == 0:
            dc = Color.DIM
            ds = '  ─'
        elif delta > 0:
            dc = Color.GREEN
            ds = f'+{delta}'
        else:
            dc = Color.RED
            ds = str(delta)

        print(f'  {Color.CYAN}{orig:>3}{Color.RESET}  '
              f'{Color.YELLOW}{ch_d:>3}{Color.RESET}  '
              f'{r:>3}  {c:>3}    '
              f'{dc}{new_pos:>9}{Color.RESET}  '
              f'{dc}{ds:>6}{Color.RESET}')


# ─── Punto de entrada ────────────────────────────────────────────────────────

def run():
    clear_screen()
    print_title('ESCÍTALA LACEDEMONIA — Cifrador por Transposición')

    print(f"""\
  {Color.CYAN}Historia:{Color.RESET}
  Usada por los lacedemonios (espartanos) ~700 a.C.
  Uno de los primeros dispositivos criptográficos conocidos.

  {Color.CYAN}Principio físico:{Color.RESET}
  • Una tira de cuero/pergamino se enrolla en un bastón cilíndrico
  • El mensaje se escribe a lo largo del bastón (fila por fila en la grilla)
  • Al desenrollar la tira, las letras quedan redistribuidas → DIFUSIÓN
  • Solo un bastón del mismo diámetro puede descifrar

  {Color.CYAN}Tipo:{Color.RESET} Transposición columnar
  {Color.CYAN}Clave:{Color.RESET} diámetro = letras por vuelta (columnas de la grilla)
""")

    print_separator()
    print(f'  {Color.BOLD}► Configuración del bastón:{Color.RESET}')
    cols = input_int('    Letras por vuelta / diámetro (cols, 2-12): ', min_val=2, max_val=12)
    rows = input_int('    Longitud del bastón / vueltas  (filas, 2-12): ', min_val=2, max_val=12)

    print(f'\n  {Color.BOLD}► Mensaje:{Color.RESET}')
    message = input_str('    Ingrese el mensaje: ', min_len=2)

    msg_clean = message.upper().replace(' ', '')
    total = cols * rows
    padded = _pad(msg_clean, cols, rows)

    print_separator()
    print(f'  {Color.CYAN}Resumen:{Color.RESET}')
    print(f'  • Bastón:  {cols} cols × {rows} vueltas = {total} posiciones')
    print(f'  • Mensaje: {Color.YELLOW}{msg_clean}{Color.RESET} ({len(msg_clean)} chars)')
    if len(msg_clean) < total:
        print(f'  • Relleno: {Color.DIM}{padded}{Color.RESET} (+{total - len(msg_clean)} {repr(PAD)})')
    elif len(msg_clean) > total:
        print(f'  • {Color.YELLOW}Truncado a {total} chars{Color.RESET}')

    # FASE 1
    print_separator()
    print(f'  {Color.BOLD}FASE 1 — Tira plana (mensaje original){Color.RESET}\n')
    _print_strip(padded, 'Tira sin enrollar:', color=Color.YELLOW)

    # FASE 2
    print_separator()
    input(f'\n  {Color.BOLD}[ENTER] → FASE 2: Enrollar en el bastón...{Color.RESET}')
    grid = _animate_winding(padded, cols, rows)

    # FASE 3
    input(f'\n  {Color.BOLD}[ENTER] → FASE 3: Leer columnas (cifrar)...{Color.RESET}')
    cipher = _animate_reading(grid, cols, rows)

    # FASE 4
    clear_screen()
    print_title('ESCÍTALA — FASE 4: Tiras comparadas')
    print(f'\n  {Color.BOLD}Original (enrollada y escrita):{Color.RESET}\n')
    _print_strip(padded, 'Tira plana original:', color=Color.YELLOW)
    print()
    _print_strip(cipher, 'Tira desenrollada (cifrado):', color=Color.CYAN)

    # FASE 5
    print_separator()
    print(f'  {Color.BOLD}FASE 5 — Análisis de DIFUSIÓN{Color.RESET}')
    _show_diffusion(padded, cols, rows)

    # FASE 6 — Verificación
    print_separator()
    print(f'  {Color.BOLD}FASE 6 — Verificación del descifrado{Color.RESET}\n')
    decrypted, _ = decrypt(cipher, cols, rows)

    print(f'  Original:   {Color.YELLOW}{padded}{Color.RESET}')
    print(f'  Cifrado:    {Color.CYAN}{cipher}{Color.RESET}')
    print(f'  Descifrado: {Color.YELLOW}{decrypted}{Color.RESET}')

    ok = decrypted == padded.rstrip(PAD)
    if ok:
        print(f'\n  {Color.GREEN}{Color.BOLD}✓ Descifrado correcto con mismo bastón '
              f'(cols={cols}, filas={rows}){Color.RESET}')
        print(f'  {Color.GREEN}  Misma clave + misma operación = reversible.{Color.RESET}')
    else:
        print(f'\n  {Color.RED}✗ Error en verificación.{Color.RESET}')

    print_separator()
    again = input('  ¿Probar otro mensaje? (s/n): ').strip().lower()
    if again == 's':
        run()
