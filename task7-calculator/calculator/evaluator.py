"""Вычисление дерева выражения."""

from . import operations
from .config import PREVIOUS
from .errors import CalculatorError

_BINARY = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": operations.divide,
    "^": operations.power,
}


def evaluate(node, previous=None):
    """Рекурсивно вычислить узел дерева, построенного :func:`parser.parse`.

    Args:
        node: узел дерева (кортеж).
        previous: значение символа ``_`` или ``None``, если его ещё нет.

    Raises:
        CalculatorError: если ``_`` использован до первого результата.
    """
    kind = node[0]
    if kind == "num":
        return node[1]
    if kind == "prev":
        if previous is None:
            raise CalculatorError(
                f"предыдущего результата ещё нет, '{PREVIOUS}' пока использовать нельзя"
            )
        return previous
    if kind == "neg":
        return -evaluate(node[1], previous)
    if kind == "pos":
        return evaluate(node[1], previous)
    return _BINARY[kind](evaluate(node[1], previous), evaluate(node[2], previous))
