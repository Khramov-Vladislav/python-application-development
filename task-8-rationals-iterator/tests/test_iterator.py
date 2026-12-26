from fractions import Fraction
from itertools import islice

from src.rationalnumbersiterator import RationalNumbersIterator


def test_first_elements_and_zero_once() -> None:
    it = RationalNumbersIterator()
    first_20 = list(islice(it, 20))

    assert first_20.count(Fraction(0, 1)) == 1
    assert Fraction(1, 1) in first_20
    assert Fraction(-1, 1) in first_20


def test_no_duplicates() -> None:
    it = RationalNumbersIterator()
    items = list(islice(it, 500))

    assert len(items) == len(set(items))


def test_canonical_form() -> None:
    it = RationalNumbersIterator()

    for frac in islice(it, 200):
        assert frac.denominator > 0
        if frac.numerator == 0:
            assert frac.denominator == 1


def test_reaches_target() -> None:
    target = Fraction(-3, 4)
    found = any(frac == target for frac in islice(RationalNumbersIterator(), 100))

    assert found


def test_iterator_protocol() -> None:
    it = RationalNumbersIterator()

    assert iter(it) is it
    assert next(it) != next(it)