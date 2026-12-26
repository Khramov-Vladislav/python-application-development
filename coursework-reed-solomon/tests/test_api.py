import httpx
import pytest

from reed_solomon.api import app
from reed_solomon.codec import K, M, N

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as test_client:
        yield test_client


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_encode_and_decode_reference_vector(client, reference_vector):
    response = await client.post(
        "/encode",
        json={"message": list(bytes.fromhex(reference_vector["message_hex"])), "n": N, "k": K, "m": M},
    )
    assert response.status_code == 200
    assert response.json() == {"codeword": list(bytes.fromhex(reference_vector["codeword_hex"]))}

    received = bytes.fromhex(reference_vector["received_hex"])
    response = await client.post("/decode", json={"codeword": list(received)})
    assert response.status_code == 200
    assert response.json() == {
        "message": list(bytes.fromhex(reference_vector["expected_message_hex"])),
        "codeword": list(bytes.fromhex(reference_vector["expected_codeword_hex"])),
        "corrected_count": len(reference_vector["error_positions"]),
        "corrected_positions": reference_vector["error_positions"],
    }


@pytest.mark.parametrize(("url", "field", "length"), [
    ("/encode", "message", K),
    ("/decode", "codeword", N),
])
@pytest.mark.parametrize(("parameter", "value"), [("n", 254), ("k", 222), ("m", 7), ("m", 8.0)])
async def test_invalid_parameters(client, url, field, length, parameter, value):
    response = await client.post(url, json={field: [0] * length, parameter: value})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", parameter]


@pytest.mark.parametrize(("url", "field", "length"), [
    ("/encode", "message", K),
    ("/decode", "codeword", N),
])
async def test_invalid_blocks(client, url, field, length):
    for size in (length - 1, length + 1):
        response = await client.post(url, json={field: [0] * size})
        assert response.status_code == 422
        assert response.json()["detail"][0]["loc"] == ["body", field]

    for symbol in (-1, 256, "2", 2.0, True, None):
        response = await client.post(url, json={field: [0] * (length - 1) + [symbol]})
        assert response.status_code == 422
        assert response.json()["detail"][0]["loc"] == ["body", field, length - 1]


@pytest.mark.parametrize(("url", "field", "length"), [
    ("/encode", "message", K),
    ("/decode", "codeword", N),
])
@pytest.mark.parametrize("literal", ["1e309", "NaN"])
async def test_nonfinite_symbol(client, url, field, length, literal):
    symbols = ",".join(["0"] * (length - 1) + [literal])
    response = await client.post(
        url,
        content=f'{{"{field}": [{symbols}]}}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert response.headers["Content-Type"] == "application/json"
    detail = response.json()["detail"]
    assert detail[0]["loc"] == ["body", field, length - 1]
    assert detail[0]["msg"]


async def test_missing_or_malformed_json(client):
    responses = (
        await client.post("/encode", json={}),
        await client.post("/encode", content="{", headers={"Content-Type": "application/json"}),
    )
    for response in responses:
        assert response.status_code == 422
        assert response.json()["detail"]


async def test_uncorrectable_word(client, uncorrectable_word):
    response = await client.post("/decode", json={"codeword": list(uncorrectable_word)})
    assert response.status_code == 409
    assert "Uncorrectable codeword" in response.json()["detail"]


async def test_unknown_route(client):
    response = await client.get("/unknown")
    assert response.status_code == 404
    assert response.json()["detail"]
