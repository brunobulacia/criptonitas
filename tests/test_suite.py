"""
Suite de pruebas — Proyecto Criptografía y Seguridad Informática.
Solo stdlib: unittest.
Ejecutar: python3 tests/test_suite.py
"""

import unittest
import sys
import os
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.escitala import encrypt, decrypt, _pad
from modules.clases_equivalencia import equivalence_class, all_classes
from modules.propiedades_zn import (check_commutative, check_associative,
                                     check_distributive)
from modules.reducibilidad import compute_sum_steps, compute_product_steps
from modules.restos_negativos import positive_remainder, steps_negative_remainder
from modules.vernam_baudot import (
    xor_bits, code_to_bits, bits_to_code, char_to_bits,
    message_to_codes, codes_to_bits_flat, bits_flat_to_codes,
    vernam_encrypt, vernam_decrypt, CHAR_TO_BAUDOT, BAUDOT_TABLE
)


# ═══════════════════════════════════════════════════════════
# 1. Escítala Lacedemonia
# ═══════════════════════════════════════════════════════════

class TestEscitala(unittest.TestCase):

    def test_ejemplo_clasico(self):
        # ATACAREMOS en bastón cols=4, filas=3
        cipher, grid, padded = encrypt('ATACAREMOS', 4, 3)
        self.assertEqual(padded, 'ATACAREMOS__')
        self.assertEqual(len(cipher), 12)
        # Col 0: A,A,O  Col 1: T,R,S  Col 2: A,E,_  Col 3: C,M,_
        self.assertEqual(cipher, 'AAOTRSAE_CM_')

    def test_roundtrip_varios_mensajes(self):
        casos = [
            ('HOLA', 2, 2),
            ('ATAQUE', 3, 2),
            ('CRIPTOGRAFIA', 4, 3),
            ('A', 2, 2),
            ('LACEDEMONIOS', 4, 3),
        ]
        for msg, cols, rows in casos:
            with self.subTest(msg=msg, cols=cols, rows=rows):
                cipher, _, padded = encrypt(msg, cols, rows)
                decrypted, _ = decrypt(cipher, cols, rows)
                self.assertEqual(decrypted, msg.upper().replace(' ', ''))

    def test_padding_correcto(self):
        padded = _pad('AB', 3, 3)
        self.assertEqual(len(padded), 9)
        self.assertTrue(padded.startswith('AB'))
        self.assertEqual(padded[2:], '_______')

    def test_truncacion(self):
        padded = _pad('ABCDEFGHIJ', 2, 2)
        self.assertEqual(len(padded), 4)
        self.assertEqual(padded, 'ABCD')

    def test_mensaje_exacto_sin_relleno(self):
        padded = _pad('ABCD', 2, 2)
        self.assertEqual(padded, 'ABCD')
        self.assertNotIn('_', padded)

    def test_grid_dimensiones(self):
        _, grid, _ = encrypt('HOLA', 2, 2)
        self.assertEqual(len(grid), 2)
        self.assertEqual(len(grid[0]), 2)

    def test_cifrado_longitud_cols_por_rows(self):
        cols, rows = 3, 4
        cipher, _, _ = encrypt('MENSAJE', cols, rows)
        self.assertEqual(len(cipher), cols * rows)

    def test_decrypt_produce_padded_base(self):
        cols, rows = 4, 3
        msg = 'ATACAREMOS'
        cipher, _, padded = encrypt(msg, cols, rows)
        decrypted, _ = decrypt(cipher, cols, rows)
        self.assertEqual(decrypted, msg)


# ═══════════════════════════════════════════════════════════
# 2. Clases de Equivalencia
# ═══════════════════════════════════════════════════════════

class TestClasesEquivalencia(unittest.TestCase):

    def test_clase_basica(self):
        cls = equivalence_class(3, 7, count=5)
        self.assertEqual(cls, [3, 10, 17, 24, 31])

    def test_clase_cero(self):
        cls = equivalence_class(0, 5, count=4)
        self.assertEqual(cls, [0, 5, 10, 15])

    def test_todas_clases_cantidad(self):
        for n in [2, 5, 7, 11, 13]:
            with self.subTest(n=n):
                classes = all_classes(n)
                self.assertEqual(len(classes), n)

    def test_representantes_canonicos(self):
        n = 7
        classes = all_classes(n)
        self.assertEqual(set(classes.keys()), set(range(n)))

    def test_particion_completa(self):
        # Los representantes 0..n-1 cubren todos los restos posibles
        n = 11
        classes = all_classes(n)
        for r in range(n):
            self.assertIn(r, classes)
            for elem in classes[r]:
                self.assertEqual(elem % n, r)

    def test_reduccion_de_resto(self):
        # equivalence_class normaliza el resto dado
        cls = equivalence_class(14, 7, count=3)
        self.assertEqual(cls[0], 0)  # 14 mod 7 = 0


# ═══════════════════════════════════════════════════════════
# 3. Propiedades en Z_n
# ═══════════════════════════════════════════════════════════

class TestPropiedadesZn(unittest.TestCase):

    def test_conmutativa_suma(self):
        ok_a, ok_m, *_ = check_commutative(3, 5, 7)
        self.assertTrue(ok_a)
        self.assertTrue(ok_m)

    def test_conmutativa_universal(self):
        n = 17
        for a in range(0, n, 3):
            for b in range(0, n, 4):
                ok_a, ok_m, *_ = check_commutative(a, b, n)
                with self.subTest(a=a, b=b, n=n):
                    self.assertTrue(ok_a)
                    self.assertTrue(ok_m)

    def test_asociativa(self):
        ok_a, ok_m, *_ = check_associative(2, 3, 4, 11)
        self.assertTrue(ok_a)
        self.assertTrue(ok_m)

    def test_asociativa_universal(self):
        n = 13
        for a in range(0, n, 2):
            for b in range(0, n, 3):
                for c in range(0, n, 4):
                    ok_a, ok_m, *_ = check_associative(a, b, c, n)
                    with self.subTest(a=a, b=b, c=c):
                        self.assertTrue(ok_a)
                        self.assertTrue(ok_m)

    def test_distributiva(self):
        ok, *_ = check_distributive(3, 4, 5, 13)
        self.assertTrue(ok)

    def test_distributiva_universal(self):
        n = 19
        for a in range(0, n, 4):
            for b in range(0, n, 5):
                c = (a + b) % n
                ok, *_ = check_distributive(a, b, c, n)
                with self.subTest(a=a, b=b, c=c):
                    self.assertTrue(ok)


# ═══════════════════════════════════════════════════════════
# 4. Reducibilidad
# ═══════════════════════════════════════════════════════════

class TestReducibilidad(unittest.TestCase):

    def test_suma_reducida_resultado_correcto(self):
        numbers = [100, 200, 300, 400]
        n = 7
        result, steps = compute_sum_steps(numbers, n)
        self.assertEqual(result, sum(numbers) % n)

    def test_producto_reducido_resultado_correcto(self):
        numbers = [10, 20, 30]
        n = 11
        result, steps = compute_product_steps(numbers, n)
        expected = 1
        for v in numbers:
            expected *= v
        self.assertEqual(result, expected % n)

    def test_suma_pasos_acumulacion(self):
        numbers = [3, 5, 7]
        n = 11
        _, steps = compute_sum_steps(numbers, n)
        self.assertEqual(len(steps), 3)
        # Cada paso: (acc_prev, val, raw, new_acc)
        self.assertEqual(steps[0], (0, 3, 3, 3))
        self.assertEqual(steps[1], (3, 5, 8, 8))
        self.assertEqual(steps[2], (8, 7, 15, 4))  # 15 mod 11 = 4

    def test_producto_pasos_acumulacion(self):
        numbers = [3, 4]
        n = 11
        _, steps = compute_product_steps(numbers, n)
        self.assertEqual(steps[0], (1, 3, 3, 3))
        self.assertEqual(steps[1], (3, 4, 12, 1))  # 12 mod 11 = 1

    def test_numeros_grandes_sin_desborde(self):
        # Sin reducibilidad, 999^10 sería enorme. Con reducibilidad: acotado
        numbers = [999] * 10
        n = 997
        result, steps = compute_product_steps(numbers, n)
        # Verificar que todos los acc intermedios son < n
        for acc, val, raw, new_acc in steps:
            self.assertLess(new_acc, n)
        self.assertEqual(result, pow(999, 10, n))


# ═══════════════════════════════════════════════════════════
# 5. Restos Negativos
# ═══════════════════════════════════════════════════════════

class TestRestosNegativos(unittest.TestCase):

    def test_ejemplo_clasico(self):
        # -37 mod 27 = 17
        self.assertEqual(positive_remainder(-37, 27), 17)

    def test_positivo_sin_cambio(self):
        self.assertEqual(positive_remainder(15, 27), 15)

    def test_cero(self):
        self.assertEqual(positive_remainder(0, 5), 0)

    def test_multiplo_de_n(self):
        self.assertEqual(positive_remainder(-14, 7), 0)
        self.assertEqual(positive_remainder(-21, 7), 0)

    def test_resultado_siempre_en_rango(self):
        for n in [5, 7, 11, 27, 100]:
            for a in range(-200, 1):
                r = positive_remainder(a, n)
                self.assertGreaterEqual(r, 0, f'{a} mod {n} = {r}')
                self.assertLess(r, n, f'{a} mod {n} = {r}')

    def test_pasos_resultado_consistente(self):
        for a, n in [(-37, 27), (-1, 5), (-100, 13), (-50, 50)]:
            result, steps = steps_negative_remainder(a, n)
            self.assertEqual(result, a % n)

    def test_congruencia(self):
        # a ≡ r (mod n) → (a - r) divisible por n
        for a in range(-50, 0):
            n = 11
            r = positive_remainder(a, n)
            self.assertEqual((a - r) % n, 0)


# ═══════════════════════════════════════════════════════════
# 6. Vernam + Baudot
# ═══════════════════════════════════════════════════════════

class TestVernamBaudot(unittest.TestCase):

    def test_code_to_bits_A(self):
        # A tiene código 1 → bits 00001
        bits = code_to_bits(1)
        self.assertEqual(bits, [0, 0, 0, 0, 1])

    def test_code_to_bits_V(self):
        # V tiene código 31 → bits 11111
        bits = code_to_bits(31)
        self.assertEqual(bits, [1, 1, 1, 1, 1])

    def test_bits_to_code_inverso(self):
        for code in range(32):
            bits = code_to_bits(code)
            self.assertEqual(bits_to_code(bits), code)

    def test_char_to_bits_A(self):
        bits = char_to_bits('A')
        # A → código 1 → 00001
        self.assertEqual(bits, [0, 0, 0, 0, 1])

    def test_char_to_bits_invalido(self):
        self.assertIsNone(char_to_bits('1'))
        self.assertIsNone(char_to_bits('!'))

    def test_xor_involutivo(self):
        # (M XOR K) XOR K = M — propiedad fundamental
        random.seed(42)
        for _ in range(50):
            bits = [random.randint(0, 1) for _ in range(5)]
            key  = [random.randint(0, 1) for _ in range(5)]
            cipher = xor_bits(bits, key)
            recovered = xor_bits(cipher, key)
            self.assertEqual(recovered, bits)

    def test_xor_cero_identidad(self):
        bits = [1, 0, 1, 1, 0]
        key  = [0, 0, 0, 0, 0]
        self.assertEqual(xor_bits(bits, key), bits)

    def test_xor_mismo_clave_cero(self):
        # M XOR M = 0 siempre
        bits = [1, 0, 1, 1, 0]
        self.assertEqual(xor_bits(bits, bits), [0, 0, 0, 0, 0])

    def test_message_to_codes(self):
        codes = message_to_codes('A')
        self.assertEqual(codes, [CHAR_TO_BAUDOT['A']])

    def test_roundtrip_bits_codes(self):
        msg = 'HOLA'
        codes = message_to_codes(msg)
        bits = codes_to_bits_flat(codes)
        recovered = bits_flat_to_codes(bits)
        self.assertEqual(recovered, codes)

    def test_vernam_roundtrip_completo(self):
        # Encrypt → Decrypt = original (a nivel de códigos)
        msg = 'LACEDEMON'
        msg_codes = message_to_codes(msg)
        n_bits = len(msg_codes) * 5
        random.seed(99)
        key = [random.randint(0, 1) for _ in range(n_bits)]
        cipher_codes = vernam_encrypt(msg_codes, key)
        dec_codes = vernam_decrypt(cipher_codes, key)
        self.assertEqual(dec_codes, msg_codes)

    def test_baudot_tabla_longitud(self):
        self.assertEqual(len(BAUDOT_TABLE), 32)

    def test_todos_chars_az_soportados(self):
        for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            if ch in CHAR_TO_BAUDOT:
                bits = char_to_bits(ch)
                self.assertIsNotNone(bits)
                self.assertEqual(len(bits), 5)

    def test_cipher_diferente_de_plaintext(self):
        # Con clave no trivial, cifrado ≠ original (estadísticamente)
        msg_codes = message_to_codes('SECRETO')
        key = [1] * (len(msg_codes) * 5)  # clave de todos 1s
        cipher_codes = vernam_encrypt(msg_codes, key)
        # Con clave de unos, cada bit se flipa → cipher ≠ msg
        self.assertNotEqual(cipher_codes, msg_codes)



if __name__ == '__main__':
    print('=' * 64)
    print('  SUITE DE PRUEBAS — Criptografía y Seguridad Informática')
    print('=' * 64)

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    clases = [
        TestEscitala,
        TestClasesEquivalencia,
        TestPropiedadesZn,
        TestReducibilidad,
        TestRestosNegativos,
        TestVernamBaudot,
    ]

    nombres = [
        '1. Escítala Lacedemonia',
        '2. Clases de Equivalencia',
        '3. Propiedades en Z_n',
        '4. Reducibilidad',
        '5. Restos Negativos',
        '6. Vernam + Baudot',
    ]

    resultados = []
    total_ok = 0
    total_fail = 0

    for cls, nombre in zip(clases, nombres):
        s = loader.loadTestsFromTestCase(cls)
        runner = unittest.TextTestRunner(stream=open(os.devnull, 'w'), verbosity=0)
        result = runner.run(s)
        ok = result.testsRun - len(result.failures) - len(result.errors)
        fail = len(result.failures) + len(result.errors)
        total_ok += ok
        total_fail += fail
        resultados.append((nombre, ok, result.testsRun, result.failures, result.errors))

    print()
    for nombre, ok, total, failures, errors in resultados:
        icon = '✓' if ok == total else '✗'
        print(f'  {icon}  {nombre:<35} {ok}/{total} tests')
        for test, trace in failures + errors:
            lines = trace.strip().split('\n')
            print(f'       → {lines[-1][:60]}')

    print()
    print('─' * 64)
    grand_total = sum(r[2] for r in resultados)
    icon = '✓' if total_fail == 0 else '✗'
    print(f'  {icon}  TOTAL: {total_ok}/{grand_total} tests pasados', end='')
    if total_fail > 0:
        print(f'  ({total_fail} fallaron)')
    else:
        print('  — todos OK')
    print('=' * 64)
    sys.exit(0 if total_fail == 0 else 1)
