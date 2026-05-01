"""
Punto 2 — Explorador de Clases de Equivalencia.
Genera todos los números equivalentes a un resto dado dentro de Z_n.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.display import Color, print_title, print_separator, input_int, clear_screen


def equivalence_class(remainder, modulus, count=20):
    """Retorna los primeros `count` elementos de la clase [remainder] mod modulus."""
    r = remainder % modulus
    return [r + modulus * k for k in range(count)]


def all_classes(modulus):
    """Retorna todas las clases de equivalencia de Z_n."""
    return {r: equivalence_class(r, modulus) for r in range(modulus)}


def run():
    clear_screen()
    print_title('CLASES DE EQUIVALENCIA — Aritmética Modular Z_n')

    print(f"""\
  {Color.CYAN}Definición:{Color.RESET}
  La clase de equivalencia [a] módulo n agrupa todos los enteros
  que dejan el mismo resto al dividirse por n.

  [a]_n = {{ a + k·n  |  k ∈ ℤ }} = {{ ..., a-2n, a-n, a, a+n, a+2n, ... }}

  {Color.CYAN}Ejemplo:{Color.RESET} [3]_7 = {{ ..., -4, 3, 10, 17, 24, ... }}
""")
    print_separator()
    print(f'  {Color.BOLD}► Parámetros:{Color.RESET}')
    modulus = input_int('    Módulo n (2-50): ', min_val=2, max_val=50)

    print(f'\n  Opciones:')
    print(f'  1. Ver clase de un resto específico')
    print(f'  2. Ver TODAS las clases de Z_{modulus}')
    choice = input_int('  Selección (1-2): ', min_val=1, max_val=2)

    print_separator()

    if choice == 1:
        r = input_int(f'    Resto (0 a {modulus-1}): ', min_val=0, max_val=modulus - 1)
        cls = equivalence_class(r, modulus, count=15)
        neg = [r - modulus * k for k in range(1, 6)]
        neg.reverse()
        full = neg + cls[:10]
        print(f'\n  {Color.BOLD}Clase [{r}] en Z_{modulus}:{Color.RESET}')
        print(f'\n  {{ ..., ', end='')
        for x in full:
            color = Color.CYAN if x == r else Color.YELLOW
            print(f'{color}{x}{Color.RESET}, ', end='')
        print('... }')
        print(f'\n  {Color.GREEN}Representante canónico: {r}{Color.RESET}')
        print(f'  {Color.GREEN}Condición: x ≡ {r} (mod {modulus}){Color.RESET}')

    else:
        classes = all_classes(modulus)
        print(f'\n  {Color.BOLD}Todas las clases de Z_{modulus}:{Color.RESET}\n')
        for rem, members in classes.items():
            members_str = ', '.join(str(x) for x in members[:8])
            print(f'  {Color.CYAN}[{rem:>2}]{Color.RESET} = {{ {Color.YELLOW}{members_str}{Color.RESET}, ... }}')
        print(f'\n  {Color.GREEN}Total: {modulus} clases (partición completa de ℤ){Color.RESET}')

    print_separator()
    again = input('  ¿Otra consulta? (s/n): ').strip().lower()
    if again == 's':
        run()
