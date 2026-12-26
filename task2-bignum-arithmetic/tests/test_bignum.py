"""Сверка длинной арифметики со встроенным int."""

import random
import unittest

from bignum import add, divide, from_string, multiply, subtract
from bignum.config import M, N


def to_int(sign, digits):
    """Собрать обычный int из знака и M-ричных цифр."""
    value = 0
    for d in digits:
        value = value * M + d
    return sign * value


def parse(text):
    """Разобрать строку в обычный int через длинное представление."""
    return to_int(*from_string(text))


class BignumTest(unittest.TestCase):
    def test_roundtrip(self):
        for text in ("0", "-0", "7", "-999", "1000", "123456789012345678901234567890"):
            self.assertEqual(parse(text), int(text))

    def test_invalid_input(self):
        for text in ("", "  ", "-", "+", "12a", "1.5"):
            with self.assertRaises(ValueError):
                from_string(text)

    def test_overflow_on_parse(self):
        with self.assertRaises(OverflowError):
            from_string("9" * (3 * N + 3))

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide(1, [5], 1, [0])

    def test_random_operations(self):
        rng = random.Random(1)
        for _ in range(300):
            x = rng.randint(-10**40, 10**40)
            y = rng.randint(-10**40, 10**40)
            a, b = from_string(str(x)), from_string(str(y))

            self.assertEqual(to_int(*add(*a, *b)), x + y)
            self.assertEqual(to_int(*subtract(*a, *b)), x - y)
            self.assertEqual(to_int(*multiply(*a, *b)), x * y)

            if y != 0:
                sq, q, sr, r = divide(*a, *b)
                eq = abs(x) // abs(y) * (1 if (x < 0) == (y < 0) else -1)
                self.assertEqual(to_int(sq, q), eq)
                self.assertEqual(to_int(sr, r), x - eq * y)


if __name__ == "__main__":
    unittest.main()
