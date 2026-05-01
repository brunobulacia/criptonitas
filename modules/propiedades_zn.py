"""
Punto 3 — Validación de Propiedades en Z_n.
Demuestra con ejemplos numéricos: asociativa, conmutativa y distributiva.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.display import Color, print_title, print_separator, input_int, clear_screen


def check_commutative(a, b, n):
    lhs = (a + b) % n
    rhs = (b + a) % n
    ok_add = lhs == rhs
    lhs_m = (a * b) % n
    rhs_m = (b * a) % n
    ok_mul = lhs_m == rhs_m
    return ok_add, ok_mul, lhs, rhs, lhs_m, rhs_m


def check_associative(a, b, c, n):
    lhs_a = ((a + b) % n + c) % n
    rhs_a = (a + (b + c) % n) % n
    lhs_m = ((a * b) % n * c) % n
    rhs_m = (a * (b * c) % n) % n
    return lhs_a == rhs_a, lhs_m == rhs_m, lhs_a, rhs_a, lhs_m, rhs_m


def check_distributive(a, b, c, n):
    lhs = (a * ((b + c) % n)) % n
    rhs = ((a * b) % n + (a * c) % n) % n
    return lhs == rhs, lhs, rhs


def _tick(ok):
    return f'{Color.GREEN}✓{Color.RESET}' if ok else f'{Color.RED}✗{Color.RESET}'


def run():
    clear_screen()
    print_title('PROPIEDADES EN Z_n — Validación con ejemplos numéricos')

    print(f"""\
  {Color.CYAN}Propiedades del cuerpo Z_n (enteros módulo n):{Color.RESET}

  Conmutativa:   a + b ≡ b + a  (mod n)    a·b ≡ b·a  (mod n)
  Asociativa:   (a+b)+c ≡ a+(b+c)(mod n)  (a·b)·c ≡ a·(b·c)(mod n)
  Distributiva:  a·(b+c) ≡ a·b + a·c      (mod n)
""")
    print_separator()
    print(f'  {Color.BOLD}► Parámetros:{Color.RESET}')
    n = input_int('    Módulo n (2-100): ', min_val=2, max_val=100)
    a = input_int(f'    Valor a (0-{n-1}): ', min_val=0, max_val=n - 1)
    b = input_int(f'    Valor b (0-{n-1}): ', min_val=0, max_val=n - 1)
    c = input_int(f'    Valor c (0-{n-1}): ', min_val=0, max_val=n - 1)

    print_separator()
    print(f'  {Color.BOLD}Verificando para a={a}, b={b}, c={c} en Z_{n}:{Color.RESET}\n')

    # Conmutativa
    ok_ca, ok_cm, la, ra, lm, rm = check_commutative(a, b, n)
    print(f'  {Color.BOLD}① Propiedad Conmutativa:{Color.RESET}')
    print(f'     Suma: ({a}+{b}) mod {n} = {la}  ↔  ({b}+{a}) mod {n} = {ra}  {_tick(ok_ca)}')
    print(f'     Prod: ({a}·{b}) mod {n} = {lm}  ↔  ({b}·{a}) mod {n} = {rm}  {_tick(ok_cm)}')

    # Asociativa
    ok_aa, ok_am, laa, raa, lam, ram = check_associative(a, b, c, n)
    print(f'\n  {Color.BOLD}② Propiedad Asociativa:{Color.RESET}')
    print(f'     Suma: (({a}+{b})+{c}) mod {n} = {laa}  ↔  ({a}+({b}+{c})) mod {n} = {raa}  {_tick(ok_aa)}')
    print(f'     Prod: (({a}·{b})·{c}) mod {n} = {lam}  ↔  ({a}·({b}·{c})) mod {n} = {ram}  {_tick(ok_am)}')

    # Distributiva
    ok_d, ld, rd = check_distributive(a, b, c, n)
    print(f'\n  {Color.BOLD}③ Propiedad Distributiva:{Color.RESET}')
    print(f'     {a}·({b}+{c}) mod {n} = {ld}  ↔  ({a}·{b} + {a}·{c}) mod {n} = {rd}  {_tick(ok_d)}')

    all_ok = ok_ca and ok_cm and ok_aa and ok_am and ok_d
    print_separator()
    if all_ok:
        print(f'  {Color.GREEN}{Color.BOLD}✓ Todas las propiedades verificadas en Z_{n} para ({a},{b},{c}).{Color.RESET}')
    else:
        print(f'  {Color.RED}Alguna propiedad falló. Revisar parámetros.{Color.RESET}')

    again = input('\n  ¿Probar otros valores? (s/n): ').strip().lower()
    if again == 's':
        run()
