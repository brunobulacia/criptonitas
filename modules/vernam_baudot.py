"""
Punto 6 — Cifrador de Vernam con código Baudot.

Baudot (ITA-1): 32 símbolos de 5 bits.
  Hoyo en cinta perforada = 1, ausencia = 0.
  Tabla Letters Shift (LTRS).

XOR es involutivo: (M XOR K) XOR K = M
→ descifrado = mismo algoritmo con misma clave.

Representación interna: códigos numéricos 0-31 (no strings).
Esto garantiza el roundtrip perfecto incluso para códigos sin
carácter imprimible (posiciones NUL en la tabla).
"""

import os
import sys
import random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.display import Color, print_title, print_separator, input_int, input_str, clear_screen

# Tabla Baudot ITA-1 Letters Shift — índice = código 5 bits
# '·' = posición sin carácter imprimible definido (NUL / no asignado)
BAUDOT_TABLE = [
    '·', 'A', 'E', '\n', 'Y', 'U', 'I', 'O',
    '·', 'F', 'X', '·',  'T', '·', 'S', 'K',
    '·', 'H', 'N', 'M',  'L', 'R', 'G', 'D',
    '·', 'J', 'B', 'Z',  '·', 'W', 'C', 'V',
]

# Mapa inverso: carácter → código
CHAR_TO_BAUDOT = {ch: code for code, ch in enumerate(BAUDOT_TABLE)
                  if ch not in ('·', '\n')}
CHAR_TO_BAUDOT[' '] = 0  # espacio → NUL por convención


# ─── Funciones puras (testeables) ────────────────────────────────────────────

def xor_bits(a, b):
    """XOR elemento a elemento de dos listas de bits iguales en longitud."""
    return [x ^ y for x, y in zip(a, b)]


def code_to_bits(code):
    """Convierte código Baudot (0-31) a lista de 5 bits, MSB primero."""
    return [(code >> (4 - i)) & 1 for i in range(5)]


def bits_to_code(bits):
    """Convierte lista de 5 bits a código Baudot (0-31)."""
    result = 0
    for b in bits:
        result = (result << 1) | b
    return result


def char_to_bits(ch):
    """Retorna 5 bits del char. None si no soportado."""
    ch = ch.upper()
    if ch not in CHAR_TO_BAUDOT:
        return None
    return code_to_bits(CHAR_TO_BAUDOT[ch])


def code_to_display(code):
    """Carácter de display para un código Baudot (puede ser '·')."""
    return BAUDOT_TABLE[code]


def message_to_codes(message):
    """Convierte string a lista de códigos Baudot. Omite chars no soportados."""
    return [CHAR_TO_BAUDOT[ch] for ch in message.upper() if ch in CHAR_TO_BAUDOT]


def codes_to_bits_flat(codes):
    """Convierte lista de códigos a lista plana de bits."""
    bits = []
    for code in codes:
        bits.extend(code_to_bits(code))
    return bits


def bits_flat_to_codes(bits):
    """Convierte lista plana de bits a lista de códigos (grupos de 5)."""
    codes = []
    for i in range(0, len(bits) - 4, 5):
        codes.append(bits_to_code(bits[i:i + 5]))
    return codes


def generate_key(n_bits):
    """Genera n_bits bits aleatorios (libreta de un solo uso)."""
    return [random.randint(0, 1) for _ in range(n_bits)]


def vernam_encrypt(msg_codes, key_bits):
    """
    Cifra lista de códigos con key_bits.
    Retorna cipher_codes (lista de ints 0-31).
    """
    msg_bits = codes_to_bits_flat(msg_codes)
    cipher_bits = xor_bits(msg_bits, key_bits[:len(msg_bits)])
    return bits_flat_to_codes(cipher_bits)


def vernam_decrypt(cipher_codes, key_bits):
    """
    Descifra lista de códigos con key_bits (mismo algoritmo — involutivo).
    Retorna msg_codes.
    """
    return vernam_encrypt(cipher_codes, key_bits)


def vernam_steps(msg_codes, key_bits):
    """
    Retorna detalle por carácter:
    (msg_code, msg_bits, key_bits_5, cipher_bits, cipher_code)
    """
    steps = []
    for i, msg_code in enumerate(msg_codes):
        mb = code_to_bits(msg_code)
        kb = key_bits[i * 5: i * 5 + 5]
        cb = xor_bits(mb, kb)
        cc = bits_to_code(cb)
        steps.append((msg_code, mb, kb, cb, cc))
    return steps


# ─── Display ─────────────────────────────────────────────────────────────────

def _bits_display(bits, color=Color.YELLOW):
    return ' '.join(f'{color}{b}{Color.RESET}' for b in bits)


def _print_table(steps, orig_chars, title):
    print(f'\n  {Color.BOLD}{title}{Color.RESET}\n')
    hdr = (f'  {"Char":>4}  {"Cód":>4}  {"Baudot msg (5 bits)":>20}  '
           f'{"Clave  (5 bits)":>16}  {"XOR    (5 bits)":>16}  '
           f'{"Cod C":>6}  {"Display":>7}')
    print(hdr)
    sep = (f'  {"────":>4}  {"────":>4}  {"──────────────────":>20}  '
           f'{"──────────────":>16}  {"──────────────":>16}  '
           f'{"─────":>6}  {"───────":>7}')
    print(sep)

    for (mc, mb, kb, cb, cc), ch in zip(steps, orig_chars):
        mb_s = ' '.join(str(b) for b in mb)
        kb_s = ' '.join(str(b) for b in kb)
        cb_s = ' '.join(str(b) for b in cb)
        disp = code_to_display(cc)
        disp_show = disp if disp != '·' else f'{Color.DIM}·{Color.RESET}'
        print(f'  {Color.CYAN}{ch:>4}{Color.RESET}  '
              f'{mc:>4}  '
              f'{Color.YELLOW}{mb_s:>20}{Color.RESET}  '
              f'{Color.MAGENTA}{kb_s:>16}{Color.RESET}  '
              f'{Color.GREEN}{cb_s:>16}{Color.RESET}  '
              f'{cc:>6}  '
              f'{Color.CYAN}{disp_show:>7}{Color.RESET}')


def _show_involutive(msg_code, mb, kb, cb, cc, orig_char):
    re_xor = xor_bits(cb, kb)
    recovered_code = bits_to_code(re_xor)
    recovered_char = code_to_display(recovered_code)

    print(f'\n  {Color.BOLD}Propiedad involutiva del XOR — carácter "{orig_char}":{Color.RESET}')
    print(f'  M (orig)   = {" ".join(str(b) for b in mb)}  → código {msg_code} = "{orig_char}"')
    print(f'  K (clave)  = {" ".join(str(b) for b in kb)}')
    print(f'  M XOR K    = {" ".join(str(b) for b in cb)}  → código {cc}  (cifrado)')
    print(f'  C XOR K    = {" ".join(str(b) for b in re_xor)}  → código {recovered_code} (descifrado)')

    ok = recovered_code == msg_code
    icon = f'{Color.GREEN}✓{Color.RESET}' if ok else f'{Color.RED}✗{Color.RESET}'
    print(f'  {icon} Recuperado: código {recovered_code} = "{recovered_char}"  '
          f'{"== original" if ok else "ERROR"}')


# ─── Punto de entrada ────────────────────────────────────────────────────────

def run():
    clear_screen()
    print_title('CIFRADOR DE VERNAM + CÓDIGO BAUDOT — One-Time Pad')

    print(f"""\
  {Color.CYAN}Código Baudot (ITA-1):{Color.RESET}
  Desarrollado por Émile Baudot (~1870) para telegrafía.
  5 bits por símbolo → 2^5 = 32 códigos posibles.
  Hoyo en cinta perforada = 1, ausencia de hoyo = 0.

  {Color.CYAN}Cifrador de Vernam (One-Time Pad):{Color.RESET}
  • Clave aleatoria de IGUAL longitud que el mensaje
  • Cifrado:    C = M XOR K  (bit a bit)
  • Descifrado: M = C XOR K  (mismo algoritmo)
  • XOR involutivo: (M XOR K) XOR K = M

  {Color.CYAN}Seguridad:{Color.RESET} Con clave aleatoria y de un solo uso → irrompible
  (demostrado por Claude Shannon, 1949)
""")

    print_separator()
    print(f'  {Color.BOLD}Tabla Baudot ITA-1 (Letters Shift):{Color.RESET}\n')
    for code in range(32):
        ch = BAUDOT_TABLE[code]
        bits = ' '.join(str(b) for b in code_to_bits(code))
        disp = ch if ch not in ('·', '\n') else ('·' if ch == '·' else '\\n')
        print(f'  {code:>2}: {Color.YELLOW}{bits}{Color.RESET}  →  {Color.CYAN}{disp:>2}{Color.RESET}', end='   ')
        if (code + 1) % 4 == 0:
            print()

    print_separator()
    supported = sorted(ch for ch in CHAR_TO_BAUDOT if ch != ' ')
    print(f'  {Color.BOLD}Caracteres soportados (A-Z):{Color.RESET}')
    print('  ' + '  '.join(f'{Color.YELLOW}{ch}{Color.RESET}' for ch in supported))

    print_separator()
    print(f'  {Color.BOLD}► Mensaje (letras A-Z y espacio):{Color.RESET}')
    message = input_str('    Mensaje: ', min_len=1)

    msg_clean = message.upper()
    valid_chars = [ch for ch in msg_clean if ch in CHAR_TO_BAUDOT]

    if not valid_chars:
        print(f'  {Color.RED}Sin caracteres Baudot válidos.{Color.RESET}')
        return

    msg_codes = message_to_codes(''.join(valid_chars))
    n_bits = len(msg_codes) * 5
    key = generate_key(n_bits)

    print(f'\n  {Color.CYAN}Caracteres válidos:{Color.RESET} '
          f'{Color.YELLOW}{"".join(valid_chars)}{Color.RESET} '
          f'({len(valid_chars)} chars, {n_bits} bits)')

    print(f'\n  {Color.CYAN}Clave aleatoria ({n_bits} bits):{Color.RESET}')
    key_display = ' '.join(str(b) for b in key)
    print(f'  {Color.MAGENTA}{key_display}{Color.RESET}')

    print_separator()

    # Cifrado
    enc_steps = vernam_steps(msg_codes, key)
    _print_table(enc_steps, valid_chars, 'CIFRADO: M XOR K (código Baudot → XOR → código cifrado)')

    cipher_codes = [s[4] for s in enc_steps]
    cipher_display = ''.join(code_to_display(c) for c in cipher_codes)
    print(f'\n  {Color.BOLD}Texto cifrado (códigos Baudot): {Color.RESET}'
          f'{Color.CYAN}{cipher_codes}{Color.RESET}')
    print(f'  {Color.BOLD}Display:                        {Color.RESET}'
          f'{Color.CYAN}{cipher_display}{Color.RESET}')

    # Descifrado
    print_separator()
    dec_steps = vernam_steps(cipher_codes, key)
    cipher_display_chars = [code_to_display(c) for c in cipher_codes]
    _print_table(dec_steps, cipher_display_chars, 'DESCIFRADO: C XOR K (mismo algoritmo — involutivo)')

    dec_codes = [s[4] for s in dec_steps]
    decrypted = ''.join(
        code_to_display(c) for c in dec_codes
        if code_to_display(c) not in ('·', '\n')
    )
    original = ''.join(valid_chars)
    ok = dec_codes == msg_codes

    print(f'\n  {Color.BOLD}Original:   {Color.YELLOW}{original}{Color.RESET}')
    print(f'  {Color.BOLD}Descifrado: {Color.YELLOW}{decrypted}{Color.RESET}')
    icon = f'{Color.GREEN}✓{Color.RESET}' if ok else f'{Color.RED}✗{Color.RESET}'
    print(f'  {icon} {"Roundtrip perfecto — descifrado correcto" if ok else "Error"}')

    # Demostración involutiva
    print_separator()
    first = enc_steps[0]
    _show_involutive(first[0], first[1], first[2], first[3], first[4], valid_chars[0])

    print_separator()
    again = input('  ¿Cifrar otro mensaje? (s/n): ').strip().lower()
    if again == 's':
        run()
