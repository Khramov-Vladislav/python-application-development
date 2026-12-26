"""Интерактивный калькулятор вещественных чисел без использования eval."""

from .errors import CalculatorError
from .evaluator import evaluate
from .parser import parse
from .tokenizer import tokenize


def calculate(text, previous=None):
    """Вычислить значение выражения, записанного строкой.

    Args:
        text: текст выражения.
        previous: предыдущий результат (значение символа ``_``) или ``None``.

    Returns:
        Результат вычисления типа ``float``.

    Raises:
        CalculatorError: если выражение записано неверно.
    """
    return evaluate(parse(tokenize(text)), previous)
