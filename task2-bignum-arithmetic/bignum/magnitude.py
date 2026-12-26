"""Операции над модулями чисел (списками M-ричных цифр без знака)."""

from .config import M, N


def compare_abs(a, b):
    """Сравнить два числа по модулю.

    Args:
        a: Список цифр первого числа.
        b: Список цифр второго числа.

    Returns:
        1, если ``|a| > |b|``; -1, если ``|a| < |b|``; 0, если равны.
    """
    if len(a) > len(b):
        return 1
    if len(a) < len(b):
        return -1
    for i in range(len(a)):
        if a[i] > b[i]:
            return 1
        if a[i] < b[i]:
            return -1
    return 0


def add_abs(a, b):
    """Сложить два числа по модулю.

    Args:
        a: Список цифр первого слагаемого.
        b: Список цифр второго слагаемого.

    Returns:
        Список цифр суммы.

    Raises:
        OverflowError: Сумма не помещается в N цифр.
    """
    result = []
    carry = 0
    i = len(a) - 1
    j = len(b) - 1

    while i >= 0 or j >= 0 or carry:
        digit_a = a[i] if i >= 0 else 0
        digit_b = b[j] if j >= 0 else 0
        total = digit_a + digit_b + carry
        result.append(total % M)
        carry = total // M
        i -= 1
        j -= 1

    result.reverse()

    if len(result) > N:
        raise OverflowError("Результат превышает максимальную разрядность N")

    return result


def subtract_abs(a, b):
    """Вычесть одно число из другого по модулю.

    Args:
        a: Список цифр уменьшаемого.
        b: Список цифр вычитаемого, причём ``|a| >= |b|``.

    Returns:
        Нормализованный список цифр разности.

    Raises:
        ValueError: Если ``|a| < |b|``.
    """
    if compare_abs(a, b) < 0:
        raise ValueError("Для этой функции должно выполняться |a| >= |b|")

    result = []
    borrow = 0
    i = len(a) - 1
    j = len(b) - 1

    while i >= 0:
        digit_a = a[i]
        digit_b = b[j] if j >= 0 else 0
        value = digit_a - digit_b - borrow
        if value < 0:
            value += M
            borrow = 1
        else:
            borrow = 0
        result.append(value)
        i -= 1
        j -= 1

    result.reverse()

    while len(result) > 1 and result[0] == 0:
        result.pop(0)

    return result
