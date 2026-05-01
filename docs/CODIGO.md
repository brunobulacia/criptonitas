# Guía de Uso — Criptografía y Seguridad Informática


## Archivos del Proyecto

```
proyecto/
├── gui_main.py                     — Aplicación principal (ejecutar esto)
├── requirements.txt                — Sin dependencias externas
├── DOCUMENTACION.md                — Documentación técnica completa
├── README.md                       — Este archivo
├── core/
│   └── display.py                  — Utilidades de color para consola
├── modules/
│   ├── escitala.py                 — Módulo 1: cifrado por transposición
│   ├── clases_equivalencia.py      — Módulo 2: clases de equivalencia en Z_n
│   ├── propiedades_zn.py           — Módulo 3: propiedades algebraicas de Z_n
│   ├── reducibilidad.py            — Módulo 4: reducibilidad modular paso a paso
│   ├── restos_negativos.py         — Módulo 5: restos negativos y CCR
│   └── vernam_baudot.py            — Módulo 6: cifrador Vernam + código Baudot
└── tests/
    └── test_suite.py               — 46 tests unitarios automáticos
```

---

## Cómo Ejecutar

**Interfaz gráfica (recomendado):**
```bash
python3 gui_main.py
```

**Tests automáticos:**
```bash
python3 tests/test_suite.py
```

---

## Módulos

### 1 · Escítala (`escitala.py`)
Cifrado por transposición columnar. El mensaje se escribe en una grilla fila por fila y se lee columna por columna, simulando el bastón espartano.  
**Funciones:** `encrypt(msg, cols, rows)` → `(cipher, grid, padded)` · `decrypt(cipher, cols, rows)` → `(plain, _)`

### 2 · Clases de Equivalencia (`clases_equivalencia.py`)
Genera la clase `[r]_n = { r + k·n | k ∈ ℤ }` o la tabla completa de `Z_n`.  
**Funciones:** `equivalence_class(r, n, cnt)` · `all_classes(n)`

### 3 · Propiedades Z_n (`propiedades_zn.py`)
Verifica numéricamente conmutatividad, asociatividad y distributividad en `Z_n` para valores concretos.  
**Funciones:** `check_commutative(a, b, n)` · `check_associative(a, b, c, n)` · `check_distributive(a, b, c, n)`

### 4 · Reducibilidad (`reducibilidad.py`)
Calcula sumas o productos modulares paso a paso, manteniendo el acumulador en `[0, n-1]` para evitar desborde.  
**Funciones:** `compute_sum_steps(nums, n)` · `compute_product_steps(nums, n)`

### 5 · Restos Negativos (`restos_negativos.py`)
Resuelve `a mod n` para valores negativos, mostrando el proceso de suma de múltiplos de `n` hasta llegar al CCR.  
**Funciones:** `positive_remainder(a, n)` · `steps_negative_remainder(a, n)`

### 6 · Vernam + Baudot (`vernam_baudot.py`)
Cifrado One-Time Pad sobre el código telegráfico Baudot ITA-1 (5 bits/símbolo). Demuestra XOR bit a bit y la propiedad involutiva.  
**Funciones:** `message_to_codes` · `generate_key` · `vernam_steps` · `code_to_display`

---

## Visualizaciones Interactivas

Cada módulo muestra un canvas gráfico que se actualiza al calcular:

| Módulo | Visualización |
|--------|---------------|
| Escítala | Grilla coloreada por columna |
| Clases Equiv. | Reloj modular Z_n |
| Propiedades Z_n | Cajas con ambos miembros de la ecuación |
| Reducibilidad | Gráfico de barras del acumulador por paso |
| Restos Negativos | Línea numérica con CCR, punto `a` y resultado |
| Vernam + Baudot | Bloques de bits: Mensaje ⊕ Clave = Cifrado |

---

## Flujo de Comunicación entre Capas

### 1 · `display.py` → módulos de `modules/`

`core/display.py` provee utilidades de presentación para **consola** (códigos ANSI). Los seis módulos lo importan al inicio del archivo:

```python
# presente en todos los módulos
from core.display import Color, print_title, print_separator, input_int, clear_screen
```

Sin embargo, estas utilidades **solo se invocan en las funciones interactivas de consola** de cada módulo (menús, impresión de resultados con color, etc.). Las funciones de cálculo puro (`encrypt`, `compute_sum_steps`, `positive_remainder`, etc.) no llaman a `display.py` en ningún momento — solo hacen cómputo y devuelven datos.

### 2 · módulos de `modules/` → `gui_main.py`

`gui_main.py` importa **únicamente las funciones de cálculo puro** de cada módulo:

```python
from modules.escitala            import encrypt, decrypt
from modules.clases_equivalencia import equivalence_class, all_classes
from modules.propiedades_zn      import check_commutative, check_associative, check_distributive
from modules.reducibilidad       import compute_sum_steps, compute_product_steps
from modules.restos_negativos    import positive_remainder, steps_negative_remainder
from modules.vernam_baudot       import message_to_codes, generate_key, vernam_steps, ...
```

Al importar estas funciones Python carga el módulo completo (incluyendo el `from core.display import ...` que está al principio de cada archivo), pero **nunca ejecuta** las funciones que usan `Color` o `print_title` — esas quedan inactivas mientras se usa la GUI.

### 3 · Clase `OutputText` — presentación en la GUI

En lugar de `print()` + `Color.*`, la GUI usa la clase `OutputText` (hereda de `ScrolledText`). Funciona como un widget de texto con etiquetas de color predefinidas:

```python
o = OutputText(parent)   # widget de texto con scroll

o.clear()                         # limpia el área
o.wl("Texto normal")              # escribe una línea
o.wl("Éxito", "green")            # línea en verde
o.wl("Error", "red")              # línea en rojo
o.wl("Resultado", "bold")         # línea en negrita
o.wl("Valor", "by")               # negrita amarilla
o.sep()                           # separador ────────
o.done()                          # bloquea edición y sube al inicio
```

**Etiquetas disponibles:** `accent`, `green`, `red`, `yellow`, `cyan`, `blue`, `subtext`, `bold`, `ba/bg/br/by/bc` (negrita + color).

### Esquema General

```
                ┌─────────────────────────────────────────┐
                │         core/display.py                 │
                │  Color, print_title, print_box, ...     │
                └────────────────┬────────────────────────┘
                                 │ importado por (nivel de módulo)
                                 ▼
         ┌───────────────────────────────────────────────────┐
         │              modules/*.py                         │
         │                                                   │
         │  funciones interactivas (consola) → usan display  │
         │  funciones de cálculo puro        → NO usan nada  │
         └────────────────────┬──────────────────────────────┘
                              │ solo funciones de cálculo puro
                              ▼
         ┌───────────────────────────────────────────────────┐
         │                gui_main.py                        │
         │                                                   │
         │  llama a encrypt(), compute_sum_steps(), etc.     │
         │  recibe datos (listas, strings, tuplas)           │
         │                                                   │
         │  OutputText.wl(texto, tag) → resultado con color  │
         │  Canvas._redraw()          → visualización gráfica│
         └───────────────────────────────────────────────────┘
```
