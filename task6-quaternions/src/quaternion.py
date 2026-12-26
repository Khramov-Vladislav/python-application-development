from __future__ import annotations
from math import sqrt

class Quaternion:
    def __init__(self, scalar: float, vector: tuple[float, float, float]) :
        self.scalar = scalar
        self.vector = vector
        self._inverse: Quaternion | None = None
    
    def __add__(self, other: Quaternion) -> Quaternion:
        """Метод сложения кватернионов"""
        new_scalar = self.scalar + other.scalar
        new_vector = (self.vector[0] + other.vector[0], self.vector[1] + other.vector[1], self.vector[2] + other.vector[2])
        return Quaternion(new_scalar, new_vector)

    def __mul__(self, other: Quaternion) -> Quaternion:
        """Метод умножения кватернионов"""
        new_scalar = (self.scalar * other.scalar - sum((self.vector[0] * other.vector[0], self.vector[1] * other.vector[1], self.vector[2] * other.vector[2])))
        tup_first = tuple(i * self.scalar for i in other.vector)
        tup_second = tuple(i * other.scalar for i in self.vector)
        tup_third = (
                            self.vector[1] * other.vector[2] - self.vector[2] * other.vector[1], 
                            self.vector[2] * other.vector[0] - self.vector[0] * other.vector[2], 
                            self.vector[0] * other.vector[1] - self.vector[1] * other.vector[0]
        )
        new_vector = (
            tup_first[0] + tup_second[0] + tup_third[0],
            tup_first[1] + tup_second[1] + tup_third[1],
            tup_first[2] + tup_second[2] + tup_third[2]
        )
        return Quaternion(new_scalar, new_vector)

    def conjugate(self) -> Quaternion:
        """Метод сопряжения кватерниона"""
        new_vector = tuple(-i for i in self.vector)
        return Quaternion(self.scalar, new_vector)

    def norm(self) -> float:
        """Метод нахождения нормы кватерниона"""
        return sqrt(self.scalar**2 + self.vector[0]**2 + self.vector[1]**2 + self.vector[2]**2)

    def __truediv__(self, n: float) -> Quaternion:
        """Метод деления кватерниона на число"""
        new_scalar = self.scalar / n
        new_vector = tuple(i / n for i in self.vector)
        return Quaternion(new_scalar, new_vector)

    def inverse(self) -> Quaternion:
        """Метод нахождения обратного кватерниона"""
        if self._inverse is None:
            norm_sq = self.scalar**2 + self.vector[0]**2 + self.vector[1]**2 + self.vector[2]**2
            if norm_sq == 0:
                raise ValueError("zero quaternion has no inverse")
            self._inverse = self.conjugate() / norm_sq
        return self._inverse

    def rotate(self, v: tuple[float, float, float]) -> tuple[float, float, float]:
        """Метод поворота кватерниона по заданному вектору"""
        return (self * Quaternion(0.0, v) * self.inverse()).vector