"""
Punto 5 — Calculadora de Restos Negativos.
Resuelve congruencias con números negativos asegurando resultado en [0, n-1].
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.display import Color, print_title, print_separator, input_int, clear_screen


def positive_remainder(a, n):
    """Retorna el representante canónico positivo de a en Z_n."""
    return a % n


def steps_negative_remainder(a, n):
    """
    Retorna lista de pasos para convertir a mod n al CCR positivo.
    CCR = Conjunto Completo de Restos = {0, 1, ..., n-1}
    """
    raw = a % n
    # En Python, % siempre retorna positivo. Mostramos el proceso algebraico.
    steps = []
    steps.append(('División entera', f'{a} = {a // n} × {n} + {a % n}'))

    if a < 0:
        # Forma alternativa: sumar múltiplos de n hasta quedar en [0, n-1]
        k = (-a + n - 1) // n  # mínimo k tal que a + k*n >= 0
        equivalent = a + k * n
        steps.append(('Suma de múltiplos de n', f'{a} + {k}×{n} = {equivalent}'))
        steps.append(('Verificación rango', f'0 ≤ {equivalent} < {n}  → válido'))
    else:
        steps.append(('Rango positivo', f'0 ≤ {a % n} < {n}  → ya en CCR'))

    steps.append(('Resultado CCR', str(raw)))
    return raw, steps


def _ccr_ruler(n, highlight):
    """Imprime una recta numérica del CCR con el valor resaltado."""
    print(f'\n  {Color.BOLD}CCR de Z_{n}: {{0, 1, ..., {n-1}}}{Color.RESET}')
    ruler = '  ['
    for i in range(n):
        if i == highlight:
            ruler += f'{Color.BG_CYAN}{Color.BOLD}{i}{Color.RESET}'
        else:
            ruler += f'{Color.DIM}{i}{Color.RESET}'
        if i < n - 1:
            ruler += '|'
    ruler += ']'
    print(ruler)
    print(f'  {" " * (2 + highlight * 2)}{Color.GREEN}↑ {highlight}{Color.RESET}')


def run():
    clear_screen()
    print_title('RESTOS NEGATIVOS — Congruencias en el CCR positivo')

    print(f"""\
  {Color.CYAN}Problema:{Color.RESET}
  Al calcular a mod n con a negativo, el resultado algebraico puede
  quedar fuera del CCR (Conjunto Completo de Restos) = {{0,...,n-1}}.

  {Color.CYAN}Solución:{Color.RESET}
  Sumar suficientes múltiplos de n hasta caer en [0, n-1]:
    a mod n = a + k·n   donde k = ⌈-a/n⌉  (si a < 0)

  {Color.CYAN}Ejemplo clásico:{Color.RESET}
    -37 mod 27:  -37 + 2×27 = -37 + 54 = 17
    Verificación: 17 ∈ {{0,...,26}}  ✓
""")
    print_separator()

    print(f'  {Color.BOLD}Opciones:{Color.RESET}')
    print(f'  1. Calcular a mod n (ingresar valores)')
    print(f'  2. Ver tabla completa de restos negativos en Z_n')
    choice = input_int('  Selección (1-2): ', min_val=1, max_val=2)

    print_separator()

    if choice == 1:
        n = input_int('    Módulo n (2-100): ', min_val=2, max_val=100)
        a = input_int('    Valor a (puede ser negativo): ')

        result, steps = steps_negative_remainder(a, n)

        print(f'\n  {Color.BOLD}Calculando {a} mod {n}:{Color.RESET}\n')
        for label, detail in steps:
            print(f'  {Color.CYAN}→ {label}:{Color.RESET} {Color.YELLOW}{detail}{Color.RESET}')

        if n <= 50:
            _ccr_ruler(n, result)

        print(f'\n  {Color.GREEN}{Color.BOLD}Resultado: {a} ≡ {result} (mod {n}){Color.RESET}')

    else:
        n = input_int('    Módulo n (2-20): ', min_val=2, max_val=20)
        rng = input_int('    Rango negativo (ej. 30 → muestra -30 a 0): ', min_val=1, max_val=200)

        print(f'\n  {Color.BOLD}Tabla de restos negativos en Z_{n}:{Color.RESET}\n')
        print(f'  {"a":>6}  {"a mod n":>8}  {"equivalente en CCR":>18}')
        print(f'  {"──────":>6}  {"────────":>8}  {"──────────────────":>18}')
        for a in range(-rng, 0):
            r = a % n
            print(f'  {Color.RED}{a:>6}{Color.RESET}  '
                  f'{Color.YELLOW}{a % n:>8}{Color.RESET}  '
                  f'{Color.GREEN}{a} ≡ {r} (mod {n}){Color.RESET}')

    print_separator()
    again = input('  ¿Otra consulta? (s/n): ').strip().lower()
    if again == 's':
        run()
