"""
Punto 4 — Visualizador de Reducibilidad.
Muestra cómo calcular sumas y productos de números grandes paso a paso
aplicando la propiedad de reducibilidad (reducir en cada paso para evitar
desborde de memoria).
"""

import time
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.display import Color, print_title, print_separator, input_int, clear_screen


def compute_sum_steps(numbers, n):
    """Pura: retorna (resultado_final, lista_de_pasos)."""
    acc = 0
    steps = []
    for val in numbers:
        raw = acc + val
        new_acc = raw % n
        steps.append((acc, val, raw, new_acc))
        acc = new_acc
    return acc, steps


def compute_product_steps(numbers, n):
    """Pura: retorna (resultado_final, lista_de_pasos)."""
    acc = 1
    steps = []
    for val in numbers:
        raw = acc * val
        new_acc = raw % n
        steps.append((acc, val, raw, new_acc))
        acc = new_acc
    return acc, steps


def _animate_sum(numbers, n, delay=0.7):
    result, steps = compute_sum_steps(numbers, n)
    print(f'  {Color.BOLD}Suma reducida paso a paso:{Color.RESET}\n')
    print(f'  {"Paso":>4}  {"Acum. anterior":>14}  {"+ valor":>8}  {"= suma":>14}  {"mod n":>6}  {"resultado":>9}')
    print(f'  {"────":>4}  {"──────────────":>14}  {"───────":>8}  {"──────────────":>14}  {"─────":>6}  {"─────────":>9}')

    for i, (acc, val, raw, new_acc) in enumerate(steps):
        print(f'  {i+1:>4}  '
              f'{Color.YELLOW}{acc:>14}{Color.RESET}  '
              f'{Color.CYAN}+{val:>7}{Color.RESET}  '
              f'{raw:>14}  '
              f'mod {n}  '
              f'{Color.GREEN}{new_acc:>9}{Color.RESET}')
        time.sleep(delay)

    direct = sum(numbers) % n
    print(f'\n  {Color.BOLD}Resultado final: {Color.GREEN}{result}{Color.RESET}')
    print(f'  Verificación directa: sum({numbers}) mod {n} = {direct}')
    match = result == direct
    icon = f'{Color.GREEN}✓{Color.RESET}' if match else f'{Color.RED}✗{Color.RESET}'
    print(f'  {icon} {"Coinciden" if match else "No coinciden"}')
    return result


def _animate_product(numbers, n, delay=0.7):
    result, steps = compute_product_steps(numbers, n)
    print(f'  {Color.BOLD}Producto reducido paso a paso:{Color.RESET}\n')
    print(f'  {"Paso":>4}  {"Acum. anterior":>14}  {"× valor":>8}  {"= prod":>20}  {"mod n":>6}  {"resultado":>9}')
    print(f'  {"────":>4}  {"──────────────":>14}  {"───────":>8}  {"────────────────────":>20}  {"─────":>6}  {"─────────":>9}')

    for i, (acc, val, raw, new_acc) in enumerate(steps):
        print(f'  {i+1:>4}  '
              f'{Color.YELLOW}{acc:>14}{Color.RESET}  '
              f'{Color.CYAN}×{val:>7}{Color.RESET}  '
              f'{raw:>20}  '
              f'mod {n}  '
              f'{Color.GREEN}{new_acc:>9}{Color.RESET}')
        time.sleep(delay)

    direct = 1
    for v in numbers:
        direct *= v
    direct %= n
    print(f'\n  {Color.BOLD}Resultado final: {Color.GREEN}{result}{Color.RESET}')
    print(f'  Verificación directa: (∏ valores) mod {n} = {direct}')
    match = result == direct
    icon = f'{Color.GREEN}✓{Color.RESET}' if match else f'{Color.RED}✗{Color.RESET}'
    print(f'  {icon} {"Coinciden" if match else "No coinciden"}')
    return result


def run():
    clear_screen()
    print_title('REDUCIBILIDAD — Operaciones modulares sin desborde')

    print(f"""\
  {Color.CYAN}Propiedad de reducibilidad:{Color.RESET}
  (a + b) mod n = ((a mod n) + (b mod n)) mod n
  (a · b) mod n = ((a mod n) · (b mod n)) mod n

  {Color.CYAN}Por qué importa:{Color.RESET}
  Calcular primero y reducir después puede generar números enormes
  que desbordan la memoria. Reducir en cada paso mantiene los
  valores acotados dentro de [0, n-1] durante todo el cálculo.

  {Color.CYAN}Ejemplo de desborde:{Color.RESET}
  999^1000 mod 7 → el número sin reducir tiene ~3000 dígitos
  Con reducibilidad: aplicar mod 7 en cada multiplicación → máximo 6
""")
    print_separator()
    print(f'  {Color.BOLD}► Parámetros:{Color.RESET}')
    n = input_int('    Módulo n (2-10000): ', min_val=2, max_val=10000)
    count = input_int('    Cantidad de números (2-10): ', min_val=2, max_val=10)

    numbers = []
    print(f'\n  Ingrese {count} números (pueden ser grandes):')
    for i in range(count):
        val = input_int(f'    Número {i+1}: ', min_val=0)
        numbers.append(val)

    print(f'\n  Operación:')
    print(f'  1. Suma reducida')
    print(f'  2. Producto reducido')
    print(f'  3. Ambas')
    op = input_int('  Selección (1-3): ', min_val=1, max_val=3)

    print_separator()

    if op in (1, 3):
        _animate_sum(numbers, n, delay=0.6)

    if op in (2, 3):
        if op == 3:
            print_separator()
        _animate_product(numbers, n, delay=0.6)

    print_separator()
    again = input('  ¿Otra demostración? (s/n): ').strip().lower()
    if again == 's':
        run()
