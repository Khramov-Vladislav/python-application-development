"""Консольный интерфейс калькулятора."""

from . import calculate
from .config import EXIT_COMMAND, PREVIOUS
from .errors import CalculatorError
from .formatting import format_number


def print_help():
    """Вывести подсказку по использованию калькулятора."""
    print("Калькулятор вещественных чисел")
    print("Операции: + - * / ^ (или **), скобки, унарный минус.")
    print("Числа: 12, 3.5, .5, 1e-3, а также inf, +inf, -inf, nan.")
    print(f"'{PREVIOUS}' — предыдущий результат, например: {PREVIOUS} * 2")
    print(f"Для выхода введите {EXIT_COMMAND}.")


def main():
    """Запустить интерактивный цикл: читать выражения и выводить результаты.

    Пустые строки пропускаются, ошибки выводятся сообщением и не меняют
    предыдущий результат. Ввод ``q`` или конец ввода (Ctrl+D) завершает
    программу.
    """
    print_help()
    previous = None

    while True:
        try:
            text = input("\n> ")
        except EOFError:
            print()
            return

        if text.strip().lower() == EXIT_COMMAND:
            print("Выход.")
            return
        if not text.strip():
            continue

        try:
            previous = calculate(text, previous)
        except CalculatorError as error:
            print(f"Ошибка: {error}")
        else:
            print(f"= {format_number(previous)}")
