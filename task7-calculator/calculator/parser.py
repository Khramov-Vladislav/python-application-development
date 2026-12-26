"""Рекурсивный разбор выражения в дерево с учётом приоритета операций.

Грамматика (от низшего приоритета к высшему)::

    expr   = term   { ('+' | '-') term }
    term   = unary  { ('*' | '/') unary }
    unary  = ('-' | '+') unary | power
    power  = atom [ '^' unary ]
    atom   = число | '_' | '(' expr ')'

Степень правоассоциативна и сильнее унарного минуса: ``-2^2 = -4``,
``2^-1 = 0.5``, ``2^3^2 = 2^9``.

Узлы дерева — кортежи: ``("num", x)``, ``("prev",)``,
``("neg", узел)``, ``("pos", узел)``, ``(оператор, левый, правый)``.
"""

from .errors import CalculatorError
from .tokenizer import END, LPAREN, NUMBER, OP, PREV, RPAREN


class _Parser:
    """Разборщик списка токенов методом рекурсивного спуска."""

    def __init__(self, tokens):
        """Запомнить токены и встать на первый из них."""
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        """Вернуть текущий токен, не сдвигаясь."""
        return self.tokens[self.pos]

    def next(self):
        """Вернуть текущий токен и перейти к следующему."""
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def at_op(self, *ops):
        """Проверить, что текущий токен — один из операторов ``ops``."""
        kind, value = self.peek()
        return kind == OP and value in ops

    def expr(self):
        """Разобрать сумму и разность."""
        node = self.term()
        while self.at_op("+", "-"):
            op = self.next()[1]
            node = (op, node, self.term())
        return node

    def term(self):
        """Разобрать умножение и деление."""
        node = self.unary()
        while self.at_op("*", "/"):
            op = self.next()[1]
            node = (op, node, self.unary())
        return node

    def unary(self):
        """Разобрать унарные плюс и минус."""
        if self.at_op("-"):
            self.next()
            return ("neg", self.unary())
        if self.at_op("+"):
            self.next()
            return ("pos", self.unary())
        return self.power()

    def power(self):
        """Разобрать возведение в степень (правоассоциативное)."""
        base = self.atom()
        if self.at_op("^"):
            self.next()
            return ("^", base, self.unary())
        return base

    def atom(self):
        """Разобрать число, предыдущий результат или выражение в скобках."""
        kind, value = self.next()
        if kind == NUMBER:
            return ("num", value)
        if kind == PREV:
            return ("prev",)
        if kind == LPAREN:
            node = self.expr()
            if self.next()[0] != RPAREN:
                raise CalculatorError("не хватает закрывающей скобки ')'")
            return node
        if kind == RPAREN:
            raise CalculatorError("лишняя закрывающая скобка ')'")
        if kind == END:
            raise CalculatorError("выражение неполное: ожидалось число или '('")
        raise CalculatorError(f"неожиданный оператор '{value}'")


def parse(tokens):
    """Построить дерево выражения по списку токенов.

    Raises:
        CalculatorError: при синтаксической ошибке.
    """
    if tokens[0][0] == END:
        raise CalculatorError("пустое выражение")
    parser = _Parser(tokens)
    node = parser.expr()
    kind, value = parser.peek()
    if kind == RPAREN:
        raise CalculatorError("лишняя закрывающая скобка ')'")
    if kind != END:
        raise CalculatorError("пропущен оператор между операндами")
    return node
