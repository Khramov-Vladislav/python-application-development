"""Тесты калькулятора."""

import math
import unittest

from calculator import CalculatorError, calculate
from calculator.formatting import format_number

INF = math.inf


class ArithmeticTest(unittest.TestCase):
    """Базовые операции и приоритеты."""

    def test_basic(self):
        """Четыре действия и степень."""
        self.assertEqual(calculate("1 + 2"), 3)
        self.assertEqual(calculate("5 - 7"), -2)
        self.assertEqual(calculate("3 * 4"), 12)
        self.assertEqual(calculate("7 / 2"), 3.5)
        self.assertEqual(calculate("2 ^ 10"), 1024)
        self.assertEqual(calculate("2 ** 3"), 8)

    def test_priority(self):
        """Естественная очерёдность операций."""
        self.assertEqual(calculate("2 + 3 * 4"), 14)
        self.assertEqual(calculate("(2 + 3) * 4"), 20)
        self.assertEqual(calculate("10 - 4 - 3"), 3)
        self.assertEqual(calculate("100 / 10 / 5"), 2)
        self.assertEqual(calculate("2 ^ 3 ^ 2"), 512)

    def test_unary_minus(self):
        """Унарный минус и его отношение к степени."""
        self.assertEqual(calculate("-3"), -3)
        self.assertEqual(calculate("--3"), 3)
        self.assertEqual(calculate("-2 ^ 2"), -4)
        self.assertEqual(calculate("(-2) ^ 2"), 4)
        self.assertEqual(calculate("2 ^ -1"), 0.5)
        self.assertEqual(calculate("2 * -3"), -6)

    def test_number_formats(self):
        """Дробные и экспоненциальные числа."""
        self.assertEqual(calculate(".5 + 1."), 1.5)
        self.assertEqual(calculate("1e3"), 1000)
        self.assertEqual(calculate("2.5E-1"), 0.25)


class PreviousResultTest(unittest.TestCase):
    """Символ предыдущего результата."""

    def test_previous(self):
        """``_`` подставляет переданное значение."""
        self.assertEqual(calculate("_ * 2", 5), 10)
        self.assertEqual(calculate("-_", 5), -5)

    def test_no_previous(self):
        """Без предыдущего результата — ошибка."""
        with self.assertRaises(CalculatorError):
            calculate("_ + 1")


class SpecialValuesTest(unittest.TestCase):
    """Бесконечности, nan, деление на ноль."""

    def test_literals(self):
        """Литералы inf, +inf, -inf, nan."""
        self.assertEqual(calculate("inf"), INF)
        self.assertEqual(calculate("+inf"), INF)
        self.assertEqual(calculate("-inf"), -INF)
        self.assertTrue(math.isnan(calculate("NaN")))

    def test_infinity_arithmetic(self):
        """Операции с бесконечностями."""
        self.assertEqual(calculate("inf + 1"), INF)
        self.assertEqual(calculate("inf * -2"), -INF)
        self.assertEqual(calculate("1 / inf"), 0)
        self.assertTrue(math.isnan(calculate("inf - inf")))
        self.assertTrue(math.isnan(calculate("inf * 0")))
        self.assertTrue(math.isnan(calculate("inf / inf")))
        self.assertTrue(math.isnan(calculate("nan + 1")))

    def test_division_by_zero(self):
        """Деление на ноль."""
        self.assertEqual(calculate("1 / 0"), INF)
        self.assertEqual(calculate("-1 / 0"), -INF)
        self.assertEqual(calculate("1 / -0"), -INF)
        self.assertTrue(math.isnan(calculate("0 / 0")))

    def test_power_special(self):
        """Особые случаи степени."""
        self.assertEqual(calculate("0 ^ -1"), INF)
        self.assertEqual(calculate("10 ^ 1000"), INF)
        self.assertEqual(calculate("(-10) ^ 1001"), -INF)
        self.assertTrue(math.isnan(calculate("(-8) ^ 0.5")))
        self.assertEqual(calculate("2 ^ inf"), INF)
        self.assertEqual(calculate("2 ^ -inf"), 0)
        self.assertEqual(calculate("nan ^ 0"), 1)


class ErrorsTest(unittest.TestCase):
    """Некорректные выражения."""

    def test_errors(self):
        """Каждая запись вызывает CalculatorError."""
        for text in ("", "1 +", "(1 + 2", "1 + 2)", "1 2", "* 3",
                     "2 $ 3", "foo", "()", "1 + * 2"):
            with self.subTest(text=text):
                with self.assertRaises(CalculatorError):
                    calculate(text)


class FormatTest(unittest.TestCase):
    """Вывод чисел."""

    def test_format(self):
        """Форматирование специальных и обычных значений."""
        self.assertEqual(format_number(INF), "inf")
        self.assertEqual(format_number(-INF), "-inf")
        self.assertEqual(format_number(math.nan), "nan")
        self.assertEqual(format_number(0.1 + 0.2), "0.3")
        self.assertEqual(format_number(3.0), "3")


if __name__ == "__main__":
    unittest.main()
