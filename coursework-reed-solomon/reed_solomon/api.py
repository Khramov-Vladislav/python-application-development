"""JSON REST service for a single RS(255, 223) block."""

from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .codec import K, M, N, ReedSolomon, UncorrectableError
from .field import GF256

Symbol = Annotated[int, Field(strict=True, ge=0, lt=GF256.SIZE)]
Message = Annotated[list[Symbol], Field(min_length=K, max_length=K)]
Codeword = Annotated[list[Symbol], Field(min_length=N, max_length=N)]


class CodeParameters(BaseModel):
    model_config = ConfigDict(extra="forbid")

    n: Annotated[int, Field(strict=True, ge=N, le=N)] = N
    k: Annotated[int, Field(strict=True, ge=K, le=K)] = K
    m: Annotated[int, Field(strict=True, ge=M, le=M)] = M


class EncodeRequest(CodeParameters):
    message: Message


class DecodeRequest(CodeParameters):
    codeword: Codeword


class HealthResponse(BaseModel):
    status: Literal["ok"]


class EncodeResponse(BaseModel):
    codeword: Codeword


class DecodeResponse(EncodeResponse):
    message: Message
    corrected_positions: list[int]
    corrected_count: int


class ErrorResponse(BaseModel):
    detail: str


app = FastAPI(title="Reed–Solomon RS(255, 223)", version="1.0.0")
codec = ReedSolomon()


@app.exception_handler(RequestValidationError)
async def handle_request_validation(_: Request, error: RequestValidationError) -> JSONResponse:
    # Raw input and error context may contain values that JSON cannot represent.
    detail = [
        {key: item[key] for key in ("loc", "msg", "type")}
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


@app.get("/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/encode")
def encode(body: EncodeRequest) -> EncodeResponse:
    return EncodeResponse(codeword=list(codec.encode(body.message)))


@app.post("/decode", responses={409: {"model": ErrorResponse, "description": "Uncorrectable word"}})
def decode(body: DecodeRequest) -> DecodeResponse:
    try:
        result = codec.decode(body.codeword)
    except UncorrectableError as error:
        raise HTTPException(status_code=409, detail=f"Uncorrectable codeword: {error}") from error
    return DecodeResponse(
        message=list(result.message),
        codeword=list(result.codeword),
        corrected_positions=list(result.corrected_positions),
        corrected_count=len(result.corrected_positions),
    )
