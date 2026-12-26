"""Форматирование результата для вывода."""

import math

from .config import PRECISION


def format_number(value):
    """Преобразовать число в строку: ``inf``, ``-inf``, ``nan`` или обычная запись."""
    if math.isnan(value):
        return "nan"
    if math.isinf(value):
        return "inf" if value > 0 else "-inf"
    return format(value, f".{PRECISION}g")
