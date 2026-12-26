"""Преобразование между десятичными строками и M-ричным представлением.

Число представляется парой ``(sign, digits)``, где ``sign`` — это 1 или -1,
а ``digits`` — список M-ричных цифр, старшая цифра стоит первой.
"""

from .config import M, N, WIDTH


def from_string(number):
    """Преобразовать десятичную строку в M-ричное представление.

    Args:
        number: Строка с целым числом, опционально со знаком ``+`` или ``-``.
            Пробелы по краям игнорируются.

    Returns:
        Кортеж ``(sign, digits)``. Ноль всегда возвращается как ``(1, [0])``.

    Raises:
        ValueError: Строка пустая или содержит недопустимые символы.
        OverflowError: Число не помещается в N M-ричных цифр.
    """
    number = number.strip()

    if not number:
        raise ValueError("Пустое число")

    sign = 1

    if number.startswith("-"):
        sign = -1
        number = number[1:]
    elif number.startswith("+"):
        number = number[1:]

    if not number:
        raise ValueError("Пустое число")

    if not all(char in "0123456789" for char in number):
        raise ValueError(f"Недопустимое число: {number}")

    number = number.lstrip("0")

    if not number:
        return 1, [0]

    digits = [0]

    for char in number:
        decimal_digit = ord(char) - ord("0")

        carry = decimal_digit

        for i in range(len(digits) - 1, -1, -1):
            value = digits[i] * 10 + carry
            digits[i] = value % M
            carry = value // M

        if carry:
            digits.insert(0, carry)

        if len(digits) > N:
            raise OverflowError(
                "Число превышает максимальную разрядность N"
            )

    return sign, digits


def to_string(sign, number):
    """Преобразовать M-ричное число в строку для вывода.

    Args:
        sign: Знак числа (1 или -1).
        number: Список M-ричных цифр, старшая первой.

    Returns:
        Строковое представление, например ``"1 000 005"``.
    """
    body = " ".join(
        [str(number[0])] + [str(d).zfill(WIDTH) for d in number[1:]]
    )

    if sign == -1 and number != [0]:
        return "-" + body

    return body
