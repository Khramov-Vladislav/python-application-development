"""Reed–Solomon RS(255, 223) over GF(256)."""

from .codec import DecodeResult, ReedSolomon, UncorrectableError
from .field import GF256

__all__ = ["DecodeResult", "GF256", "ReedSolomon", "UncorrectableError"]
