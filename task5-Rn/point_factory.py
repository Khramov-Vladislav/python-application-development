"""Фабрика классов точек в R^n с динамической размерностью.

Модуль предоставляет функцию :func:`make_point_class`, которая создаёт
(или достаёт из кэша) класс точки с ровно ``n`` координатными атрибутами
``x0, x1, ..., x(n-1)``. Каждый атрибут управляется экземпляром
:class:`CoordDescriptor`, который проверяет тип присваиваемого значения.
"""

from __future__ import annotations

from functools import lru_cache


class CoordDescriptor:
    """Дескриптор координаты точки.

    При присваивании значения проверяет, что оно является числом
    (``int`` или ``float``). Поскольку ``bool`` — подкласс ``int``,
    значения ``True``/``False`` также принимаются (это соответствует
    буквальной формулировке «int или float»). При неверном типе
    возбуждается :class:`TypeError`.

    Attributes:
        name: Имя атрибута, устанавливается автоматически через
            ``__set_name__``.
    """

    def __init__(self) -> None:
        """Инициализирует дескриптор без имени (оно будет задано позже)."""
        self.name: str | None = None

    def __set_name__(self, owner: type, name: str) -> None:
        """Запоминает имя атрибута, к которому привязан дескриптор.

        Args:
            owner: Класс-владелец дескриптора.
            name: Имя атрибута.
        """
        self.name = name

    def __get__(self, obj, objtype: type | None = None):
        """Возвращает значение координаты или сам дескриптор.

        Args:
            obj: Экземпляр точки (``None``, если доступ через класс).
            objtype: Класс-владелец.

        Returns:
            Значение координаты либо сам дескриптор при доступе через класс.

        Raises:
            AttributeError: Если координата ещё не была инициализирована.
        """
        if obj is None:
            return self
        try:
            return obj.__dict__[self.name]
        except KeyError:
            raise AttributeError(
                f"Coordinate '{self.name}' has not been initialized"
            ) from None

    def __set__(self, obj, value) -> None:
        """Устанавливает значение координаты с проверкой типа.

        Args:
            obj: Экземпляр точки.
            value: Присваиваемое значение.

        Raises:
            TypeError: Если ``value`` не является ``int`` или ``float``.
        """
        if not isinstance(value, (int, float)):
            raise TypeError(
                f"Coordinate '{self.name}' must be int or float, "
                f"got {type(value).__name__}"
            )
        obj.__dict__[self.name] = value

    def __repr__(self) -> str:
        """Возвращает читаемое представление дескриптора."""
        return f"CoordDescriptor(name={self.name!r})"


# Имя, указанное при первом вызове make_point_class для данного n.
# Поскольку кэш lru_cache ключуется только по n (см. _build_cached),
# последующие вызовы с тем же n возвращают тот же класс и игнорируют name.
_first_names: dict[int, str | None] = {}


@lru_cache(maxsize=None)
def _build_cached(n: int) -> type:
    """Создаёт (кэшируемо) класс точки для размерности ``n``.

    Args:
        n: Размерность пространства.

    Returns:
        Класс точки с именем, сохранённым при первом вызове для ``n``.
    """
    return _create_point_class(n, _first_names.get(n))


def make_point_class(n: int, name: str | None = None) -> type:
    """Фабрика классов точек в R^n.

    Создаёт (или возвращает закэшированный) класс с ровно ``n`` атрибутами
    ``x0, x1, ..., x(n-1)``. Каждый атрибут управляется экземпляром
    :class:`CoordDescriptor`. Кэширование выполняется через
    :func:`functools.lru_cache` и привязано **только к ``n``**: повторные
    вызовы с одним и тем же ``n`` возвращают один и тот же класс, а параметр
    ``name`` учитывается только при первом вызове для данного ``n``.

    Args:
        n: Размерность пространства (положительное целое).
        name: Имя класса. Если ``None``, используется ``f"Point{n}"``.
            Игнорируется, если класс для данного ``n`` уже создан.

    Returns:
        Класс точки соответствующей размерности.

    Raises:
        TypeError: Если ``n`` не ``int`` (или ``bool``) либо ``name``
            не ``str``/``None``.
        ValueError: Если ``n <= 0``.
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError(f"n must be int, got {type(n).__name__}")
    if n <= 0:
        raise ValueError(f"n must be positive, got {n}")
    if name is not None and not isinstance(name, str):
        raise TypeError(f"name must be str or None, got {type(name).__name__}")

    if n not in _first_names:
        _first_names[n] = name
    return _build_cached(n)


def _create_point_class(n: int, name: str | None) -> type:
    """Создаёт новый класс точки в R^n.

    Args:
        n: Размерность (положительное целое, проверяется вызывающей стороной).
        name: Имя класса; если ``None`` — ``f"Point{n}"``.

    Returns:
        Новый класс с координатными атрибутами ``x0..x(n-1)`` и методом
        ``to_tuple``.
    """
    cls_name = name if name is not None else f"Point{n}"

    def __init__(self, *args) -> None:
        if len(args) != n:
            raise TypeError(
                f"{cls_name}() takes exactly {n} positional arguments "
                f"but {len(args)} were given"
            )
        for i, value in enumerate(args):
            setattr(self, f"x{i}", value)

    def to_tuple(self) -> tuple:
        return tuple(getattr(self, f"x{i}") for i in range(n))

    namespace = {
        "__init__": __init__,
        "to_tuple": to_tuple,
        "__doc__": f"Точка в R^{n}.",
        "__module__": __name__,
    }
    for i in range(n):
        namespace[f"x{i}"] = CoordDescriptor()

    return type(cls_name, (object,), namespace)