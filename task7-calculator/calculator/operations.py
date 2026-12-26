"""Арифметические операции над float по правилам IEEE 754.

Деление на ноль и степень не приводят к исключениям: результатом
становятся ``inf``, ``-inf`` или ``nan``.
"""

import math


def divide(a, b):
    """Разделить ``a`` на ``b``.

    Деление ненулевого числа на ноль даёт ``±inf`` (знак зависит от знаков
    делимого и нуля), а ``0/0`` и ``nan/0`` дают ``nan``.
    """
    if b == 0:
        if a == 0 or math.isnan(a):
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


def _is_odd_integer(x):
    """Проверить, что ``x`` — нечётное целое число."""
    return math.isfinite(x) and x == math.floor(x) and x % 2 == 1


def power(a, b):
    """Возвести ``a`` в степень ``b``.

    Особые случаи: ``0 ^ отрицательное`` даёт ``inf`` (``-inf`` для ``-0.0``
    и нечётной степени), отрицательное число в дробной степени — ``nan``,
    переполнение — ``±inf``. Остальное повторяет :func:`math.pow`
    (например, ``1 ^ nan = 1``, ``nan ^ 0 = 1``).
    """
    try:
        return math.pow(a, b)
    except OverflowError:
        negative = a < 0 and _is_odd_integer(b)
        return -math.inf if negative else math.inf
    except ValueError:
        if a == 0 and b < 0:
            negative = math.copysign(1.0, a) < 0 and _is_odd_integer(b)
            return -math.inf if negative else math.inf
        return math.nan
