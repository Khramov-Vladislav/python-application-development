import json
from pathlib import Path

import pytest

REFERENCE_DATA = json.loads(Path(__file__).with_name("test_vectors.json").read_text(encoding="utf-8-sig"))


@pytest.fixture(scope="session")
def reference_parameters():
    return REFERENCE_DATA["code"]


@pytest.fixture(scope="session", params=REFERENCE_DATA["vectors"], ids=lambda vector: vector["name"])
def reference_vector(request):
    return request.param


@pytest.fixture(scope="session")
def reference_codeword():
    vector = next(vector for vector in REFERENCE_DATA["vectors"] if vector["name"] == "no_errors")
    return bytes.fromhex(vector["codeword_hex"])


@pytest.fixture
def uncorrectable_word(reference_codeword):
    damaged = bytearray(reference_codeword)
    for position in range(17):
        damaged[position] ^= position + 1
    return bytes(damaged)
