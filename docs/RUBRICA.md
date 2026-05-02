# Rúbrica de Evaluación — Criptografía y Seguridad Informática

**Total: 100 puntos**

---

## 1. Implementación Funcional — 30 pts

| Criterio | Pts |
|---|---|
| Los 6 módulos ejecutan sin errores | 10 |
| Cada módulo produce resultados correctos | 10 |
| Manejo de entradas inválidas / casos borde | 5 |
| Flujo completo: cifrado → descifrado → verificación | 5 |

---

## 2. Correctitud Criptográfica — 15 pts

| Criterio | Pts |
|---|---|
| Escítala: transposición columnar correcta | 3 |
| Clases de equivalencia: partición correcta de ℤ | 2 |
| Propiedades Z_n: verificación conmutativa, asociativa, distributiva | 2 |
| Reducibilidad: propiedad `(a+b) mod n = ((a mod n)+(b mod n)) mod n` | 3 |
| Restos negativos: resultado siempre en CCR [0, n-1] | 2 |
| Vernam + Baudot: XOR involutivo, roundtrip perfecto | 3 |

---

## 3. Diseño Modular — 10 pts

| Criterio | Pts |
|---|---|
| Separación lógica pura / interfaz (funciones testeables) | 4 |
| Estructura de carpetas coherente (`core/`, `modules/`, `tests/`) | 3 |
| Sin dependencias externas en los algoritmos (solo stdlib) | 3 |

---

## 4. Interfaz de Usuario — 10 pts

| Criterio | Pts |
|---|---|
| GUI gráfica funcional (no solo consola) | 4 |
| Navegación clara entre módulos | 3 |
| Mensajes de error / validación de entrada | 3 |

---

## 5. Visualización — 10 pts

| Criterio | Pts |
|---|---|
| Escítala: grilla visual con celdas coloreadas | 2 |
| Clases: reloj modular interactivo | 2 |
| Reducibilidad: gráfico de barras por paso | 2 |
| Restos negativos: línea numérica CCR | 2 |
| Vernam: bloques de bits M / K / ⊕ | 2 |

---

## 6. Documentación Técnica — 10 pts

| Criterio | Pts |
|---|---|
| Objetivo por módulo | 2 |
| Descripción del algoritmo | 2 |
| Explicación matemática con fórmulas | 3 |
| Ejemplo resuelto paso a paso | 2 |
| Manual de uso de la interfaz | 1 |

---

## 7. Pruebas y Validación — 5 pts

| Criterio | Pts |
|---|---|
| Suite de tests automatizados (unittest) | 2 |
| Cobertura de los 6 módulos | 2 |
| Todos los tests pasan (`46/46 OK`) | 1 |

---

## 8. Innovación — 5 pts

| Criterio | Pts |
|---|---|
| Elementos adicionales más allá de lo requerido | 3 |
| Originalidad en la presentación / visualización | 2 |

---

## 9. Presentación Oral — 5 pts

| Criterio | Pts |
|---|---|
| Explicación clara de los conceptos criptográficos | 3 |
| Demostración en vivo del sistema | 2 |

---

## Resumen

| # | Criterio | Pts |
|---|---|---|
| 1 | Implementación funcional | 30 |
| 2 | Correctitud criptográfica | 15 |
| 3 | Diseño modular | 10 |
| 4 | Interfaz de usuario | 10 |
| 5 | Visualización | 10 |
| 6 | Documentación técnica | 10 |
| 7 | Pruebas y validación | 5 |
| 8 | Innovación | 5 |
| 9 | Presentación oral | 5 |
| | **TOTAL** | **100** |
