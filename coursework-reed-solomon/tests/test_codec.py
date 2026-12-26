from random import Random

import pytest

from reed_solomon import ReedSolomon, UncorrectableError
from reed_solomon.codec import FIRST_ROOT, K, M, MAX_ERRORS, N


@pytest.fixture(scope="module")
def codec():
    return ReedSolomon()


def test_generator(codec):
    assert bytes(codec.generator) == bytes.fromhex(
        "01 74 40 34 AE 36 7E 10 C2 A2 21 21 9D B0 C5 E1 "
        "0C 3B 37 FD E4 94 2F B3 B9 18 8A FD 14 8E 37 AC 58"
    )
    assert all(codec.polynomials.evaluate(codec.generator, root) == 0 for root in codec.roots)


def test_reference_code_parameters(codec, reference_parameters):
    assert {
        "m": M,
        "primitive_poly": codec.field.PRIMITIVE_POLYNOMIAL,
        "alpha": codec.field.ALPHA,
        "n": N,
        "k": K,
        "t": MAX_ERRORS,
        "b": FIRST_ROOT,
    } == {
        **reference_parameters,
        "primitive_poly": int(reference_parameters["primitive_poly"], 16),
        "alpha": int(reference_parameters["alpha"], 16),
    }


def test_reference_vector(codec, reference_vector):
    message = bytes.fromhex(reference_vector["message_hex"])
    codeword = bytes.fromhex(reference_vector["codeword_hex"])
    received = bytes.fromhex(reference_vector["received_hex"])
    positions = tuple(reference_vector["error_positions"])
    magnitudes = bytes.fromhex(" ".join(reference_vector["error_magnitudes_hex"]))
    syndromes = bytes.fromhex(" ".join(reference_vector["syndromes_hex"]))

    assert codec.encode(message) == codeword
    damaged = bytearray(codeword)
    for position, magnitude in zip(positions, magnitudes, strict=True):
        damaged[position] ^= magnitude
    assert damaged == received
    assert bytes(codec.syndromes(received)) == syndromes

    decoded = codec.decode(received)
    assert decoded.codeword == bytes.fromhex(reference_vector["expected_codeword_hex"])
    assert decoded.message == bytes.fromhex(reference_vector["expected_message_hex"])
    assert decoded.corrected_positions == positions


def test_zero_message(codec):
    assert codec.encode(bytes(K)) == bytes(N)
    assert codec.decode(bytes(N)).message == bytes(K)


@pytest.mark.parametrize("position", [0, K - 1, K, N - 1])
def test_single_error_at_block_boundaries(codec, reference_codeword, position):
    damaged = bytearray(reference_codeword)
    damaged[position] ^= 0x80
    result = codec.decode(damaged)
    assert result.codeword == reference_codeword
    assert result.corrected_positions == (position,)


@pytest.mark.parametrize("count", range(1, MAX_ERRORS + 1))
def test_random_blocks_within_radius(codec, count):
    rng = Random(26081 + count)
    for _ in range(4):
        message = rng.randbytes(K)
        codeword = codec.encode(message)
        damaged = bytearray(codeword)
        positions = sorted(rng.sample(range(N), count))
        for position in positions:
            damaged[position] ^= rng.randrange(1, 256)
        received = bytes(damaged)
        result = codec.decode(damaged)
        assert damaged == received
        assert result.message == message
        assert result.codeword == codeword
        assert result.corrected_positions == tuple(positions)


def test_sixteen_errors_across_message_and_parity(codec, reference_codeword):
    positions = (0, 1, 7, 18, 29, 50, 76, 100, 145, 180, 218, 222, 223, 239, 251, 254)
    damaged = bytearray(reference_codeword)
    for number, position in enumerate(positions, start=1):
        damaged[position] ^= 16 * number - 1
    result = codec.decode(damaged)
    assert result.codeword == reference_codeword
    assert result.corrected_positions == positions


def test_uncorrectable_seventeen_errors(codec, uncorrectable_word):
    with pytest.raises(UncorrectableError):
        codec.decode(uncorrectable_word)


def test_seventeen_errors_can_be_within_radius_of_another_codeword(codec):
    # A generator polynomial padded on the left is itself a weight-33 codeword.
    other_codeword = bytes(N - len(codec.generator)) + bytes(codec.generator)
    damaged_zero = other_codeword[:-MAX_ERRORS] + bytes(MAX_ERRORS)
    assert sum(value != 0 for value in damaged_zero) == 17
    assert sum(a != b for a, b in zip(damaged_zero, other_codeword)) == MAX_ERRORS
    assert codec.decode(damaged_zero).codeword == other_codeword


@pytest.mark.parametrize(("method", "size"), [("encode", K), ("decode", N)])
def test_validate_blocks(codec, method, size):
    operation = getattr(codec, method)
    for length in (0, size - 1, size + 1):
        with pytest.raises(ValueError, match=f"exactly {size}"):
            operation(bytes(length))
    for symbol in (-1, 256, "1", True):
        with pytest.raises(ValueError, match="GF\\(256\\)"):
            operation([0] * (size - 1) + [symbol])
