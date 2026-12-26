import pytest

from reed_solomon import GF256
from reed_solomon.polynomial import PolynomialArithmetic


@pytest.fixture
def field():
    return GF256()


@pytest.fixture
def polynomials(field):
    return PolynomialArithmetic(field)


def binary_polynomial_product(a, b):
    product = 0
    for bit in range(8):
        if b & (1 << bit):
            product ^= a << bit
    for degree in range(14, 7, -1):
        if product & (1 << degree):
            product ^= 0x11D << (degree - 8)
    return product


def test_exponents_and_logarithms(field):
    assert field.exp[:9] == (1, 2, 4, 8, 16, 32, 64, 128, 0x1D)
    assert sorted(field.exp) == list(range(1, 256))
    assert field.log[0] is None
    for exponent, element in enumerate(field.exp):
        assert field.log[element] == exponent
    assert field.alpha_power(255) == 1
    assert field.alpha_power(-1) == field.exp[-1]


def test_arithmetic(field):
    assert field.add(0xFA, 0x0F) == 0xF5
    assert field.subtract(0xFA, 0x0F) == 0xF5
    for a in range(256):
        for b in range(256):
            assert field.multiply(a, b) == binary_polynomial_product(a, b)


def test_inverse_division_and_powers(field):
    for element in range(1, 256):
        inverse = field.inverse(element)
        assert field.multiply(element, inverse) == 1
        assert field.divide(0, element) == 0
        assert field.divide(42, element) == field.multiply(42, inverse)
        assert field.power(element, -1) == inverse
        assert field.power(element, 2) == field.multiply(element, element)
    assert field.power(0, 3) == 0
    assert field.power(0, 0) == 1
    assert field.power(2, 255) == 1
    with pytest.raises(ZeroDivisionError):
        field.inverse(0)
    with pytest.raises(ZeroDivisionError):
        field.divide(0, 0)
    with pytest.raises(ZeroDivisionError):
        field.power(0, -1)


@pytest.mark.parametrize("value", [-1, 256, 1.0, True])
def test_reject_invalid_field_elements(field, value):
    with pytest.raises(ValueError):
        field.multiply(value, 0)


def test_polynomial_basic_operations(polynomials):
    assert polynomials.add((1, 2, 3), (2, 4)) == (1, 0, 7)
    assert polynomials.add((1, 2), (1, 2)) == (0,)
    assert polynomials.multiply((1, 1), (1, 2)) == (1, 3, 2)
    assert polynomials.multiply((1, 2), (0,)) == (0,)
    assert polynomials.evaluate((1, 2, 4), 2) == 4
    assert polynomials.derivative((7, 6, 5, 4, 3)) == (6, 0, 4)
    assert polynomials.derivative((7, 0, 3)) == (0,)
    assert polynomials.derivative((3,)) == (0,)
    assert polynomials.from_roots((1, 2)) == (1, 3, 2)
    assert polynomials.from_roots(()) == (1,)


def test_polynomial_division(polynomials):
    quotient, divisor, remainder = (1, 0, 2), (5, 4), (7,)
    dividend = polynomials.add(polynomials.multiply(quotient, divisor), remainder)
    assert polynomials.divmod((0, *dividend), (0, *divisor)) == (quotient, remainder)
    assert polynomials.divmod(dividend, (1,)) == (dividend, (0,))
    assert polynomials.divmod((5,), (1, 2)) == ((0,), (5,))
    assert polynomials.divmod((0,), divisor) == ((0,), (0,))
    with pytest.raises(ZeroDivisionError):
        polynomials.divmod(dividend, (0, 0))
