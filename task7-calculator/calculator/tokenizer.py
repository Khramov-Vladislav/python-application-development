"""Разбиение строки выражения на токены."""

import re

from .config import PREVIOUS
from .errors import CalculatorError

# Типы токенов.
NUMBER = "NUMBER"
PREV = "PREV"
OP = "OP"
LPAREN = "LPAREN"
RPAREN = "RPAREN"
END = "END"

_TOKEN_RE = re.compile(
    r"""
    \s*(?:
        (?P<number>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)
      | (?P<name>[A-Za-z]+)
      | (?P<prev>%s)
      | (?P<op>\*\*|[-+*/^])
      | (?P<lparen>\()
      | (?P<rparen>\))
    )
    """ % re.escape(PREVIOUS),
    re.VERBOSE,
)

_CONSTANTS = {"inf": float("inf"), "nan": float("nan")}


def tokenize(text):
    """Разбить строку на список токенов.

    Токен — пара ``(тип, значение)``. Числа и константы ``inf``/``nan``
    превращаются в ``NUMBER`` со значением ``float``; оператор ``**``
    приводится к ``^``. В конец списка добавляется токен ``END``.

    Raises:
        CalculatorError: если встретился неизвестный символ или имя.
    """
    tokens = []
    pos = 0
    text = text.rstrip()

    while pos < len(text):
        match = _TOKEN_RE.match(text, pos)
        if match is None:
            bad = text[pos:].lstrip()[0]
            raise CalculatorError(f"неизвестный символ '{bad}'")
        pos = match.end()

        if match.group("number") is not None:
            tokens.append((NUMBER, float(match.group("number"))))
        elif match.group("name") is not None:
            name = match.group("name")
            if name.lower() not in _CONSTANTS:
                raise CalculatorError(
                    f"неизвестное имя '{name}' (допустимы inf и nan)"
                )
            tokens.append((NUMBER, _CONSTANTS[name.lower()]))
        elif match.group("prev") is not None:
            tokens.append((PREV, PREVIOUS))
        elif match.group("op") is not None:
            op = match.group("op")
            tokens.append((OP, "^" if op == "**" else op))
        elif match.group("lparen") is not None:
            tokens.append((LPAREN, "("))
        else:
            tokens.append((RPAREN, ")"))

    tokens.append((END, None))
    return tokens
