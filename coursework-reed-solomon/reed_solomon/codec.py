"""Systematic RS(255, 223) encoding and bounded-distance decoding."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from .field import GF256
from .polynomial import Polynomial, PolynomialArithmetic

M = 8
N = 255
K = 223
PARITY_SYMBOLS = N - K
MAX_ERRORS = PARITY_SYMBOLS // 2
FIRST_ROOT = 0


class UncorrectableError(ValueError):
    """The received word has no codeword within the decoding radius."""


@dataclass(frozen=True)
class DecodeResult:
    message: bytes
    codeword: bytes
    corrected_positions: tuple[int, ...]


class ReedSolomon:
    def __init__(self) -> None:
        self.field = GF256()
        self.polynomials = PolynomialArithmetic(self.field)
        self.roots = tuple(
            self.field.alpha_power(FIRST_ROOT + index) for index in range(PARITY_SYMBOLS)
        )
        self.generator = self.polynomials.from_roots(self.roots)

    @staticmethod
    def _block(symbols: Iterable[int], length: int, name: str) -> bytes:
        block = tuple(symbols)
        if len(block) != length:
            raise ValueError(f"{name} must contain exactly {length} symbols")
        for symbol in block:
            GF256.validate(symbol)
        return bytes(block)

    def encode(self, message: Iterable[int]) -> bytes:
        data = self._block(message, K, "Message")
        _, remainder = self.polynomials.divmod(data + bytes(PARITY_SYMBOLS), self.generator)
        return data + bytes(PARITY_SYMBOLS - len(remainder)) + bytes(remainder)

    def syndromes(self, codeword: Iterable[int]) -> tuple[int, ...]:
        block = self._block(codeword, N, "Codeword")
        return self._syndromes(block)

    def _syndromes(self, block: Sequence[int]) -> tuple[int, ...]:
        return tuple(self.polynomials.evaluate(block, root) for root in self.roots)

    def _berlekamp_massey(self, syndromes: Sequence[int]) -> Polynomial:
        # The recurrence uses coefficients in ascending order, starting at Λ₀.
        locator = [1] + [0] * PARITY_SYMBOLS
        previous = locator.copy()
        degree, shift, previous_discrepancy = 0, 1, 1
        for index, syndrome in enumerate(syndromes):
            discrepancy = syndrome
            for j in range(1, degree + 1):
                discrepancy ^= self.field.multiply(locator[j], syndromes[index - j])
            if discrepancy == 0:
                shift += 1
                continue

            old_locator = locator.copy()
            scale = self.field.divide(discrepancy, previous_discrepancy)
            for j in range(len(locator) - shift):
                locator[j + shift] ^= self.field.multiply(scale, previous[j])
            if 2 * degree <= index:
                degree = index + 1 - degree
                previous = old_locator
                previous_discrepancy = discrepancy
                shift = 1
            else:
                shift += 1
        return tuple(reversed(locator[:degree + 1]))

    def _chien_search(self, locator: Polynomial) -> list[tuple[int, int, int]]:
        errors = []
        for position in range(N):
            power = N - 1 - position
            inverse_location = self.field.alpha_power(-power)
            if self.polynomials.evaluate(locator, inverse_location) == 0:
                location_factor = self.field.alpha_power(power * (1 - FIRST_ROOT))
                errors.append((position, location_factor, inverse_location))
        return errors

    def decode(self, codeword: Iterable[int]) -> DecodeResult:
        received = self._block(codeword, N, "Codeword")
        syndromes = self._syndromes(received)
        if not any(syndromes):
            return DecodeResult(received[:K], received, ())

        locator = self._berlekamp_massey(syndromes)
        degree = len(locator) - 1
        if not 1 <= degree <= MAX_ERRORS:
            raise UncorrectableError(f"Error locator degree {degree} exceeds the decoding radius")
        errors = self._chien_search(locator)
        if len(errors) != degree:
            raise UncorrectableError(f"Found {len(errors)} error positions for locator degree {degree}")

        # Forney: Ω = (SΛ) mod x³² and e = X^(1−b) Ω(X⁻¹) / Λ′(X⁻¹).
        evaluator = self.polynomials.multiply(syndromes[::-1], locator)[-PARITY_SYMBOLS:]
        derivative = self.polynomials.derivative(locator)
        corrected = bytearray(received)
        for position, location_factor, inverse_location in errors:
            denominator = self.polynomials.evaluate(derivative, inverse_location)
            numerator = self.polynomials.evaluate(evaluator, inverse_location)
            if not denominator or not numerator:
                raise UncorrectableError("Could not determine a nonzero error magnitude")
            magnitude = self.field.multiply(location_factor, self.field.divide(numerator, denominator))
            corrected[position] ^= magnitude

        if any(self._syndromes(corrected)):
            raise UncorrectableError("Syndromes remain nonzero after correction")
        result = bytes(corrected)
        return DecodeResult(result[:K], result, tuple(position for position, _, _ in errors))
