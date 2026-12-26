"""Polynomials over GF(256), with coefficients in descending degree order."""

from collections.abc import Iterable, Sequence

from .field import GF256

Polynomial = tuple[int, ...]


class PolynomialArithmetic:
    def __init__(self, field: GF256) -> None:
        self.field = field

    @staticmethod
    def _trim(coefficients: Sequence[int]) -> Polynomial:
        for index, coefficient in enumerate(coefficients):
            if coefficient:
                return tuple(coefficients[index:])
        return (0,)

    def add(self, left: Sequence[int], right: Sequence[int]) -> Polynomial:
        length = max(len(left), len(right))
        a = (0,) * (length - len(left)) + tuple(left)
        b = (0,) * (length - len(right)) + tuple(right)
        return self._trim([self.field.add(x, y) for x, y in zip(a, b)])

    def multiply(self, left: Sequence[int], right: Sequence[int]) -> Polynomial:
        if not left or not right:
            return (0,)
        result = [0] * (len(left) + len(right) - 1)
        for i, a in enumerate(left):
            for j, b in enumerate(right):
                result[i + j] ^= self.field.multiply(a, b)
        return self._trim(result)

    def divmod(
        self, dividend: Sequence[int], divisor: Sequence[int]
    ) -> tuple[Polynomial, Polynomial]:
        numerator = self._trim(dividend)
        denominator = self._trim(divisor)
        if denominator == (0,):
            raise ZeroDivisionError("Division by the zero polynomial")
        if len(numerator) < len(denominator):
            return (0,), numerator

        remainder = list(numerator)
        quotient = [0] * (len(numerator) - len(denominator) + 1)
        for index in range(len(quotient)):
            if remainder[index] == 0:
                continue
            factor = self.field.divide(remainder[index], denominator[0])
            quotient[index] = factor
            for offset, coefficient in enumerate(denominator):
                remainder[index + offset] ^= self.field.multiply(factor, coefficient)
        return self._trim(quotient), self._trim(remainder[len(quotient):])

    def evaluate(self, coefficients: Sequence[int], value: int) -> int:
        result = 0
        for coefficient in coefficients:
            result = self.field.add(self.field.multiply(result, value), coefficient)
        return result

    def derivative(self, coefficients: Sequence[int]) -> Polynomial:
        degree = len(coefficients) - 1
        # In characteristic two, the coefficients of even powers differentiate to zero.
        return self._trim([
            coefficient if (degree - index) % 2 else 0
            for index, coefficient in enumerate(coefficients[:-1])
        ])

    def from_roots(self, roots: Iterable[int]) -> Polynomial:
        result = (1,)
        for root in roots:
            result = self.multiply(result, (1, root))
        return result
