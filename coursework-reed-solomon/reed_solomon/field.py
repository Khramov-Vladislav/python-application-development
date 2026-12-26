"""Arithmetic in GF(2⁸) with primitive polynomial x⁸ + x⁴ + x³ + x² + 1."""


class GF256:
    SIZE = 256
    ORDER = SIZE - 1
    PRIMITIVE_POLYNOMIAL = 0x11D
    ALPHA = 0x02

    def __init__(self) -> None:
        exp = []
        log: list[int | None] = [None] * self.SIZE
        element = 1
        for exponent in range(self.ORDER):
            exp.append(element)
            log[element] = exponent
            element <<= 1  # Multiply by alpha, i.e. by x.
            if element & self.SIZE:
                element ^= self.PRIMITIVE_POLYNOMIAL
        self.exp = tuple(exp)
        self.log = tuple(log)

    @classmethod
    def validate(cls, value: int) -> None:
        if type(value) is not int or not 0 <= value < cls.SIZE:
            raise ValueError(f"Expected a GF(256) element (integer from 0 to 255), got {value!r}")

    def add(self, a: int, b: int) -> int:
        self.validate(a)
        self.validate(b)
        return a ^ b

    subtract = add

    def multiply(self, a: int, b: int) -> int:
        self.validate(a)
        self.validate(b)
        log_a, log_b = self.log[a], self.log[b]
        if log_a is None or log_b is None:
            return 0
        return self.alpha_power(log_a + log_b)

    def divide(self, a: int, b: int) -> int:
        self.validate(a)
        self.validate(b)
        log_a, log_b = self.log[a], self.log[b]
        if log_b is None:
            raise ZeroDivisionError("Division by zero in GF(256)")
        if log_a is None:
            return 0
        return self.alpha_power(log_a - log_b)

    def inverse(self, value: int) -> int:
        return self.divide(1, value)

    def power(self, value: int, exponent: int) -> int:
        self.validate(value)
        if type(exponent) is not int:
            raise TypeError("The exponent must be an integer")
        if exponent == 0:
            return 1
        log_value = self.log[value]
        if log_value is None:
            if exponent < 0:
                raise ZeroDivisionError("Zero cannot be raised to a negative power")
            return 0
        return self.alpha_power(log_value * exponent)

    def alpha_power(self, exponent: int) -> int:
        return self.exp[exponent % self.ORDER]
