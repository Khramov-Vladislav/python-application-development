"""Сложение, вычитание и умножение знаковых длинных чисел."""

from .config import M, N
from .magnitude import add_abs, compare_abs, subtract_abs


def add(sign_a, a, sign_b, b):
    """Сложить два знаковых числа.

    Args:
        sign_a: Знак первого числа (1 или -1).
        a: Цифры первого числа.
        sign_b: Знак второго числа.
        b: Цифры второго числа.

    Returns:
        Кортеж ``(sign, digits)`` с суммой.

    Raises:
        OverflowError: Результат не помещается в N цифр.
    """
    if sign_a == sign_b:
        return sign_a, add_abs(a, b)

    cmp = compare_abs(a, b)

    if cmp == 0:
        return 1, [0]

    if cmp > 0:
        return sign_a, subtract_abs(a, b)
    else:
        return sign_b, subtract_abs(b, a)


def subtract(sign_a, a, sign_b, b):
    """Вычесть второе знаковое число из первого.

    Args:
        sign_a: Знак уменьшаемого.
        a: Цифры уменьшаемого.
        sign_b: Знак вычитаемого.
        b: Цифры вычитаемого.

    Returns:
        Кортеж ``(sign, digits)`` с разностью.

    Raises:
        OverflowError: Результат не помещается в N цифр.
    """
    return add(sign_a, a, -sign_b, b)


def multiply(sign_a, a, sign_b, b):
    """Перемножить два знаковых числа «столбиком».

    Args:
        sign_a: Знак первого множителя.
        a: Цифры первого множителя.
        sign_b: Знак второго множителя.
        b: Цифры второго множителя.

    Returns:
        Кортеж ``(sign, digits)`` с произведением. Ноль возвращается
        как ``(1, [0])``.

    Raises:
        OverflowError: Результат не помещается в N цифр.
    """
    if a == [0] or b == [0]:
        return 1, [0]

    result = [0] * (len(a) + len(b))

    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            position = i + j + 1
            result[position] += a[i] * b[j]

    for i in range(len(result) - 1, 0, -1):
        carry = result[i] // M
        result[i] %= M
        result[i - 1] += carry

    while len(result) > 1 and result[0] == 0:
        result.pop(0)

    if len(result) > N:
        raise OverflowError("Результат превышает максимальную разрядность N")

    return sign_a * sign_b, result
