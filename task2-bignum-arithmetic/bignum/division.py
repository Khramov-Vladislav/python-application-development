"""Целочисленное деление длинных чисел."""

from .arithmetic import multiply
from .config import M
from .magnitude import compare_abs, subtract_abs


def find_digit(b, remainder):
    """Подобрать очередную цифру частного бинарным поиском.

    Args:
        b: Цифры делителя.
        remainder: Цифры текущего остатка.

    Returns:
        Наибольшее ``q`` из [0, M), для которого ``b * q <= remainder``.
        Значения ``q``, при которых произведение переполняется,
        считаются слишком большими.
    """
    low, high = 0, M - 1
    while low < high:
        mid = (low + high + 1) // 2
        try:
            product = multiply(1, b, 1, [mid])[1]
        except OverflowError:
            high = mid - 1
            continue
        if compare_abs(product, remainder) <= 0:
            low = mid
        else:
            high = mid - 1
    return low


def divide(sign_a, a, sign_b, b):
    """Разделить одно знаковое число на другое с остатком.

    Args:
        sign_a: Знак делимого.
        a: Цифры делимого.
        sign_b: Знак делителя.
        b: Цифры делителя.

    Returns:
        Кортеж ``(sign_q, quotient, sign_r, remainder)``.

    Raises:
        ZeroDivisionError: Делитель равен нулю.
    """
    if b == [0]:
        raise ZeroDivisionError("Деление на ноль")

    if compare_abs(a, b) < 0:
        return 1, [0], sign_a, a[:]

    quotient = []
    remainder = [0]

    for digit in a:
        if remainder == [0]:
            remainder = [digit]
        else:
            remainder = remainder + [digit]

        while len(remainder) > 1 and remainder[0] == 0:
            remainder.pop(0)

        q = find_digit(b, remainder)
        quotient.append(q)

        if q != 0:
            product = multiply(1, b, 1, [q])[1]
            remainder = subtract_abs(remainder, product)

    while len(quotient) > 1 and quotient[0] == 0:
        quotient.pop(0)

    sign_r = sign_a if remainder != [0] else 1
    return sign_a * sign_b, quotient, sign_r, remainder
