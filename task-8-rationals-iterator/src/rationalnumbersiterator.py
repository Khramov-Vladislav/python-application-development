from fractions import Fraction
import math

class RationalNumbersIterator:
    """Итератор, перебирающий рациональные числа."""
    def __init__(self) -> None:
        self._sum_of_pq: int = 1
        self._q_denominator: int = 1
        self._sign: int = 1
        self._was_zero: bool = False
    def __iter__(self) -> "RationalNumbersIterator":
        return self
    def __next__(self) -> Fraction:
        """Метод, определяющий число в следующей итерации."""
        while True:
            abs_numerator = self._sum_of_pq - self._q_denominator
            p_numerator = self._sign * abs_numerator
            q_denominator = self._q_denominator

            if abs_numerator > 0 and self._sign == 1:
                self._sign = -1
            else:
                self._sign = 1
                if self._q_denominator < self._sum_of_pq:
                    self._q_denominator += 1
                else:
                    self._sum_of_pq += 1
                    self._q_denominator = 1

            if abs_numerator == 0:
                if not self._was_zero:
                    self._was_zero = True
                    return Fraction(0, 1)
                continue

            if math.gcd(abs_numerator, q_denominator) == 1:
                return Fraction(p_numerator, q_denominator)