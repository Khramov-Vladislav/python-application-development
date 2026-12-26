"""Консольный интерфейс калькулятора длинной арифметики."""

from .arithmetic import add, multiply, subtract
from .config import M, N
from .conversion import from_string, to_string
from .division import divide


def main():
    """Запустить интерактивный цикл: читать два числа и выводить результаты.

    Для каждой пары чисел печатаются сумма, разность, произведение,
    частное и остаток. Ввод ``q`` завершает программу.
    """
    print("Длинная арифметика")
    print(f"Основание M = {M}, разрядность N = {N}")
    print("Вводите целое число, например: 123456789")
    print("Для отрицательных чисел используйте знак '-' в начале.")
    print("Для выхода введите q.")

    while True:
        print()
        numbers = []

        for prompt in ("Введите первое число: ", "Введите второе число: "):
            while True:
                text = input(prompt)

                if text.strip().lower() == "q":
                    print("Выход.")
                    return

                try:
                    numbers.append(from_string(text))
                    break
                except (ValueError, OverflowError) as error:
                    print(f"Ошибка: {error}")

        (sign_a, a), (sign_b, b) = numbers
        str_a = to_string(sign_a, a)
        str_b = to_string(sign_b, b)

        print()
        print("Первое число:", str_a)
        print("Второе число:", str_b)
        print()

        operations = (
            ("+", "Сложение", add),
            ("-", "Вычитание", subtract),
            ("*", "Умножение", multiply),
        )
        for symbol, name, operation in operations:
            try:
                sign_r, result = operation(sign_a, a, sign_b, b)
                print(f"{str_a} {symbol} {str_b} = {to_string(sign_r, result)}")
            except OverflowError as error:
                print(f"{name}: ошибка — {error}")

        try:
            sign_q, quotient, sign_r, remainder = divide(sign_a, a, sign_b, b)
            print(f"{str_a} // {str_b} = {to_string(sign_q, quotient)}")
            print(f"{str_a} % {str_b} = {to_string(sign_r, remainder)}")
        except ZeroDivisionError as error:
            print(f"Деление: ошибка — {error}")
