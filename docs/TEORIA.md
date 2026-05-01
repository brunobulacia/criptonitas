# Documentación Técnica — Criptografía y Seguridad Informática

## Módulo 1 — Escítala Lacedemonia

### Objetivo

Simular el cifrador por transposición física-virtual de la Escítala espartana (~700 a.C.).
El usuario define el diámetro del bastón (columnas) y el sistema muestra cómo los caracteres
se redistribuyen al enrollar y leer la tira de texto, demostrando el principio de **difusión**.

### Algoritmo

**Cifrado — transposición columnar:**

1. Definir una grilla de `COLS` columnas × `ROWS` filas
2. Escribir el mensaje en la grilla **fila por fila** (izq→der, arriba→abajo)
3. Completar posiciones vacías con `_` (padding)
4. Leer el ciphertext **columna por columna** (arriba→abajo, izq→der)

**Descifrado (operación inversa):**

1. Con la misma grilla (`COLS × ROWS`), escribir el ciphertext **columna por columna**
2. Leer el plaintext **fila por fila**

### Explicación Matemática

Sea un mensaje `M` de longitud `L`, bastón de `COLS` columnas y `ROWS` filas
con `COLS × ROWS ≥ L`. Tras rellenar hasta `N = COLS × ROWS`:

```
Posición original i  →  fila r = ⌊i / COLS⌋,  columna c = i mod COLS
Posición en cipher   →  new_pos = c × ROWS + r

Desplazamiento:  Δ = new_pos − i = c·(ROWS − 1) − r·(COLS − 1)
```

**Difusión:** caracteres adyacentes en el plaintext quedan separados `ROWS` posiciones
en el ciphertext — se rompe la localidad de los caracteres.

**Clave:** el par `(COLS, ROWS)`. Sin conocerlo, revertir la transposición requiere
fuerza bruta sobre todos los pares posibles.

### Ejemplo

Mensaje: `ATACAREMOS`  |  Bastón: cols=4, filas=3

```
  Grilla (escrita fila por fila):
        C1   C2   C3   C4
  V1 │   A    T    A    C  │
  V2 │   A    R    E    M  │
  V3 │   O    S    _    _  │

  Lectura por columnas:
    Col 1 → A, A, O
    Col 2 → T, R, S
    Col 3 → A, E, _
    Col 4 → C, M, _

  Ciphertext: AAOTRSAE_CM_
```

Descifrado con mismo bastón (cols=4, filas=3) → `ATACAREMOS` ✓

### Manual de Uso (GUI)

1. Seleccionar **1 · Escítala** en la barra lateral
2. Ingresar el mensaje en el campo de texto
3. Ajustar las **columnas** (diámetro del bastón) con el selector numérico
4. Hacer clic en **"Cifrar y analizar"**
5. La salida muestra: grilla, texto cifrado, roundtrip y tabla de difusión

---

## Módulo 2 — Clases de Equivalencia en Z_n

### Objetivo

Generar y visualizar la estructura de clases de equivalencia del anillo de enteros
módulo `n`. Permite explorar una clase específica o todas las clases de `Z_n`,
ilustrando la partición completa de `ℤ`.

### Algoritmo

```
Para la clase [r] en Z_n:
  Entrada: resto r, módulo n, cantidad de términos k
  Salida:  { r, r+n, r+2n, ..., r+(k-1)·n }

Para todas las clases:
  Para r = 0, 1, ..., n-1:
    generar clase [r]
```

### Explicación Matemática

La **clase de equivalencia** de `a` módulo `n` es:

```
[a]_n = { a + k·n | k ∈ ℤ } = { ..., a−2n, a−n, a, a+n, a+2n, ... }
```

**Propiedades:**
- `Z_n` tiene exactamente `n` clases: `[0], [1], ..., [n-1]`
- Las clases particionan `ℤ` — todo entero pertenece a **exactamente una** clase
- El CCR (Conjunto Completo de Restos) es `{0, 1, ..., n-1}`
- Relación de equivalencia: `a ~ b ⟺ a ≡ b (mod n) ⟺ n | (a − b)`

### Ejemplo

Z_7: 7 clases, cada una infinita

```
[0]_7 = { ..., −7, 0,  7, 14, 21, ... }
[1]_7 = { ..., −6, 1,  8, 15, 22, ... }
[2]_7 = { ..., −5, 2,  9, 16, 23, ... }
[3]_7 = { ..., −4, 3, 10, 17, 24, ... }
...
```

Verificación: `23 mod 7 = 2` → `23 ∈ [2]_7` ✓

### Manual de Uso (GUI)

1. Seleccionar **2 · Clases Equiv.** en la barra lateral
2. Ajustar el **módulo n**, el **resto r** y la **cantidad de términos**
3. Hacer clic en:
   - **"Ver clase [r]"** — muestra la clase específica con verificación
   - **"Todas las clases"** — tabla completa de `Z_n`

---

## Módulo 3 — Propiedades Algebraicas en Z_n

### Objetivo

Verificar numéricamente las tres propiedades algebraicas fundamentales de `Z_n`
para valores concretos de `a`, `b`, `c` y `n`, mostrando ambos lados de cada ecuación.

### Algoritmo

```python
check_commutative(a, b, n):
  ok_sum = (a + b) % n == (b + a) % n
  ok_mul = (a * b) % n == (b * a) % n

check_associative(a, b, c, n):
  ok_sum = ((a+b) % n + c) % n == (a + (b+c) % n) % n
  ok_mul = ((a*b) % n * c) % n == (a * (b*c) % n) % n

check_distributive(a, b, c, n):
  ok = (a * ((b+c) % n)) % n == ((a*b) % n + (a*c) % n) % n
```

### Explicación Matemática

En el anillo `(Z_n, +, ·)` se verifican:

| Propiedad     | Suma                              | Producto                         |
|---------------|-----------------------------------|----------------------------------|
| Conmutativa   | `(a+b) ≡ (b+a) (mod n)`          | `(a·b) ≡ (b·a) (mod n)`         |
| Asociativa    | `(a+b)+c ≡ a+(b+c) (mod n)`      | `(a·b)·c ≡ a·(b·c) (mod n)`    |
| Distributiva  | `a·(b+c) ≡ a·b + a·c (mod n)`   | —                                |

Estas propiedades se derivan directamente de las propiedades de `ℤ` y la definición
de la operación módulo. Se cumplen para **todo** `n ≥ 2` y **todos** `a, b, c ∈ Z_n`.

### Ejemplo

a=5, b=8, c=3, n=7:

```
Conmutativa suma:  (5+8) mod 7 = 6  =  (8+5) mod 7 = 6  ✓
Conmutativa prod:  (5·8) mod 7 = 5  =  (8·5) mod 7 = 5  ✓
Asociativa suma:   ((5+8)+3) mod 7 = 2  =  (5+(8+3)) mod 7 = 2  ✓
Distributiva:      5·(8+3) mod 7 = 6  =  (5·8+5·3) mod 7 = 6  ✓
```

### Manual de Uso (GUI)

1. Seleccionar **3 · Propiedades Z_n**
2. Ingresar valores de `a`, `b`, `c` (0 a 999) y `n` (módulo, ≥ 2)
3. Hacer clic en **"Verificar las 3 propiedades"**
4. La salida muestra cada propiedad con ambos lados de la ecuación y el resultado ✓/✗

---

## Módulo 4 — Reducibilidad Modular

### Objetivo

Demostrar la propiedad de reducibilidad que permite calcular sumas y productos
modulares de números grandes **paso a paso**, manteniendo el acumulador dentro de
`[0, n-1]` en cada iteración para evitar desborde de memoria.

### Algoritmo

**Suma reducida:**
```
acc = 0
Para cada val en la lista:
  raw    = acc + val
  acc    = raw mod n
  registrar paso (acc_antes, val, raw, acc_nuevo)
Resultado: acc
```

**Producto reducido:**
```
acc = 1
Para cada val en la lista:
  raw    = acc × val
  acc    = raw mod n
  registrar paso (acc_antes, val, raw, acc_nuevo)
Resultado: acc
```

### Explicación Matemática

**Propiedad de reducibilidad:**

```
(a + b) mod n = ((a mod n) + (b mod n)) mod n
(a × b) mod n = ((a mod n) × (b mod n)) mod n
```

Esta propiedad es fundamental para criptografía: sin ella, calcular `999^1000 mod 7`
requeriría almacenar un número de ~3000 dígitos. Con reducibilidad, el acumulador
nunca supera `n-1` en ningún paso.

**Cota de memoria:** con reducibilidad, el valor máximo del acumulador es siempre
`≤ n-1`, independientemente del tamaño de los operandos.

### Ejemplo

Lista: [47, 83, 29], n=17

```
Paso 1:   0 + 47 =  47  mod 17 →  13
Paso 2:  13 + 83 =  96  mod 17 →  11
Paso 3:  11 + 29 =  40  mod 17 →   6

Resultado: 6
Verificación: (47+83+29) mod 17 = 159 mod 17 = 6  ✓
```

### Manual de Uso (GUI)

1. Seleccionar **4 · Reducibilidad**
2. Ingresar los números separados por comas (ej: `47, 83, 29, 61`)
3. Elegir el **módulo n**
4. Seleccionar **Suma** o **Producto**
5. Hacer clic en **"Calcular paso a paso"**
6. La tabla muestra cada iteración con el acumulador antes y después

---

## Módulo 5 — Restos Negativos

### Objetivo

Resolver congruencias con números negativos garantizando que el resultado
pertenezca al CCR (Conjunto Completo de Restos) `[0, n-1]`, mostrando
el proceso algebraico paso a paso.

### Algoritmo

```python
def positive_remainder(a, n):
    return a % n  # Python % siempre retorna ≥ 0 para n > 0

def steps_negative_remainder(a, n):
    raw = a % n
    # Paso 1: división entera
    paso1 = f"{a} = {a // n} × {n} + {a % n}"
    if a < 0:
        # Paso 2: suma de múltiplos de n hasta [0, n-1]
        k = ceil(-a / n)  # mínimo k tal que a + k*n ≥ 0
        eq = a + k * n
        paso2 = f"{a} + {k}×{n} = {eq}"
    return raw, [paso1, paso2, ...]
```

### Explicación Matemática

Para `a < 0`, el resultado de la división entera puede quedar fuera de `[0, n-1]`.
La solución es sumar el mínimo múltiplo de `n` que lleve el resultado al CCR:

```
a mod n = a + k·n   donde k = ⌈−a/n⌉  (si a < 0)
```

**Propiedades:**
- `a ≡ b (mod n) ⟺ n | (a − b)`
- Si `a < 0`: el CCR se obtiene sumando suficientes múltiplos de `n`
- Python garantiza `a % n ∈ [0, n-1]` para `n > 0` (implementación matemática correcta)
- Diferente a C/Java donde `%` puede retornar negativo

### Ejemplo

```
−37 mod 27:
  División entera: −37 = (−2) × 27 + 17
  Verificación:     −37 + 2×27 = −37 + 54 = 17
  Rango:            0 ≤ 17 < 27  ✓

  −37 ≡ 17 (mod 27)
```

### Manual de Uso (GUI)

1. Seleccionar **5 · Restos Negativos**
2. Ingresar el valor de `a` (puede ser negativo, ej: `-37`)
3. Ingresar el **módulo n**
4. Hacer clic en:
   - **"Calcular"** — muestra el proceso paso a paso para ese valor
   - **"Tabla de ejemplos"** — compara múltiples valores negativos y positivos

---

## Módulo 6 — Cifrador de Vernam + Código Baudot

### Objetivo

Implementar el cifrador de Vernam (One-Time Pad) usando el código telegráfico
Baudot ITA-1 de 5 bits por símbolo. Demuestra el XOR bit a bit, la propiedad
involutiva del XOR, y la seguridad perfecta del OTP (Shannon, 1949).

### Algoritmo

**Código Baudot ITA-1:**
- 5 bits por símbolo → 32 códigos posibles (0-31)
- Hoyo en cinta perforada = 1, ausencia = 0
- Letras A-Z + caracteres especiales

**Cifrado Vernam:**
```
1. Convertir mensaje a códigos Baudot (lista de enteros 0-31)
2. Expandir a bits planos (5 bits por código)
3. Generar clave aleatoria de igual longitud (OTP)
4. C = M ⊕ K  (XOR bit a bit)
5. Agrupar resultado en códigos de 5 bits (ciphertext)
```

**Descifrado (idéntico al cifrado — XOR involutivo):**
```
M = C ⊕ K  (misma operación, misma clave)
```

### Explicación Matemática

**XOR bit a bit:** para cada par de bits `(m, k)`:

```
0 ⊕ 0 = 0    0 ⊕ 1 = 1    1 ⊕ 0 = 1    1 ⊕ 1 = 0
```

**Propiedad involutiva:**

```
(M ⊕ K) ⊕ K = M ⊕ (K ⊕ K) = M ⊕ 0 = M
```

Esta propiedad hace que cifrado y descifrado sean **el mismo algoritmo** con la misma clave.

**Seguridad perfecta (Shannon, 1949):**  
Con clave aleatoria de longitud igual al mensaje y uso único (One-Time Pad):
- El ciphertext no revela **ninguna información** sobre el plaintext
- Es matemáticamente irrompible incluso con poder computacional infinito
- Condición: la clave debe ser verdaderamente aleatoria, de igual longitud, y usarse una sola vez

### Ejemplo

Mensaje: `HOLA`  |  Baudot: H=17, O=7, L=20, A=1

```
Char  Cód   M (5 bits)    K (5 bits)    C = M⊕K   CódC
  H    17   1 0 0 0 1     0 1 1 0 0     1 1 1 0 1   29
  O     7   0 0 1 1 1     1 0 0 1 0     1 0 1 0 1   21
  L    20   1 0 1 0 0     0 1 1 0 1     1 1 0 0 1   25
  A     1   0 0 0 0 1     1 1 0 0 0     1 1 0 0 1   25

Descifrado: C ⊕ K = M  (mismo algoritmo)  →  HOLA ✓
```

### Manual de Uso (GUI)

1. Seleccionar **6 · Vernam + Baudot**
2. Ingresar el mensaje (letras A-Z y espacio)
3. Hacer clic en:
   - **"Cifrar"** — genera clave OTP aleatoria, muestra tablas de cifrado y descifrado
   - **"Tabla Baudot"** — muestra la tabla completa ITA-1 con los 32 códigos
4. La salida incluye la demostración de la propiedad involutiva del XOR

---

## Suite de Pruebas

**Archivo:** `tests/test_suite.py`  
**Framework:** `unittest` (stdlib Python 3)  
**Total:** 46 tests en 6 clases

| Clase de test              | Tests | Módulo                 |
|----------------------------|-------|------------------------|
| `TestEscitala`             |   8   | Escítala               |
| `TestClasesEquivalencia`   |   6   | Clases de equivalencia |
| `TestPropiedadesZn`        |   6   | Propiedades Z_n        |
| `TestReducibilidad`        |   5   | Reducibilidad          |
| `TestRestosNegativos`      |   7   | Restos negativos       |
| `TestVernamBaudot`         |  14   | Vernam + Baudot        |

**Tests destacados:**

- `test_ejemplo_clasico` — verifica `ATACAREMOS` cols=4 rows=3 → cipher=`AAOTRSAE_CM_`
- `test_xor_involutivo` — 50 iteraciones con semilla fija verificando `(M⊕K)⊕K = M`
- `test_vernam_roundtrip_completo` — cifrado → descifrado al nivel de códigos Baudot
- `test_numeros_grandes_sin_desborde` — `999^10 mod 997` via reducción paso a paso
- `test_resultado_siempre_en_rango` — restos negativos siempre en `[0, n-1]`

**Ejecutar:**

```bash
python3 tests/test_suite.py
# Salida esperada: 46/46 tests pasados — todos OK
```

---

## Referencias

1. **Kahn, D.** (1967). *The Codebreakers*. Macmillan.
2. **Shannon, C.** (1949). Communication Theory of Secrecy Systems. *Bell System Technical Journal*, 28(4), 656–715.
3. **Baudot, É.** (1870). Sistema de telegrafía de 5 bits. Patente francesa.
4. **Stallings, W.** (2017). *Cryptography and Network Security* (7th ed.). Pearson.
5. **Vernam, G.** (1926). Cipher Printing Telegraph Systems. *Journal of the AIEE*, 55, 109–115.
