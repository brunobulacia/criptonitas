import os


class Color:
    RESET   = '\033[0m'
    BOLD    = '\033[1m'
    RED     = '\033[91m'
    GREEN   = '\033[92m'
    YELLOW  = '\033[93m'
    BLUE    = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN    = '\033[96m'
    WHITE   = '\033[37m'
    DIM     = '\033[2m'
    BG_BLUE   = '\033[44m'
    BG_GREEN  = '\033[42m'
    BG_RED    = '\033[41m'
    BG_YELLOW = '\033[43m'
    BG_CYAN   = '\033[46m'


def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')


def print_title(text, color=Color.CYAN):
    width = 64
    bar = '═' * width
    print(f"\n{color}{bar}{Color.RESET}")
    print(f"{color}{Color.BOLD}  {text}{Color.RESET}")
    print(f"{color}{bar}{Color.RESET}\n")


def print_separator(char='─', width=64, color=Color.CYAN):
    print(f"\n{color}{char * width}{Color.RESET}\n")


def print_box(title, lines, width=64, color=Color.CYAN):
    inner = width - 2
    bar = '─' * inner
    print(f"{color}┌{bar}┐{Color.RESET}")
    title_pad = title.center(inner)
    print(f"{color}│{Color.BOLD}{title_pad}{Color.RESET}{color}│{Color.RESET}")
    print(f"{color}├{bar}┤{Color.RESET}")
    for line in lines:
        padded = line.ljust(inner - 2)[:inner - 2]
        print(f"{color}│{Color.RESET} {padded} {color}│{Color.RESET}")
    print(f"{color}└{bar}┘{Color.RESET}")


def input_int(prompt, min_val=None, max_val=None):
    while True:
        try:
            val = int(input(prompt))
            if min_val is not None and val < min_val:
                print(f"  {Color.RED}Mínimo: {min_val}{Color.RESET}")
                continue
            if max_val is not None and val > max_val:
                print(f"  {Color.RED}Máximo: {max_val}{Color.RESET}")
                continue
            return val
        except ValueError:
            print(f"  {Color.RED}Ingrese un número entero.{Color.RESET}")


def input_str(prompt, min_len=1):
    while True:
        val = input(prompt).strip()
        if len(val) >= min_len:
            return val
        print(f"  {Color.RED}Longitud mínima: {min_len}.{Color.RESET}")
