import math
from typing import List, Tuple, Optional

# Определяем тип для точки на плоскости
Point = Tuple[float, float]


class ConvexPolygon:
    """Класс, представляющий выпуклый многоугольник на плоскости.

    При инициализации проверяет, что переданный многоугольник является выпуклым.
    Вершины хранятся в порядке против часовой стрелки (CCW).

    Attributes:
        vertices (List[Point]): Список вершин многоугольника.
    """

    def __init__(self, vertices: List[Point]):
        """Инициализирует выпуклый многоугольник.

        Args:
            vertices (List[Point]): Список кортежей (x, y), задающих вершины.

        Raises:
            ValueError: Если передано менее 3 вершин, есть нулевое ребро,
                площадь равна нулю или не выпуклый.
        """
        if len(vertices) < 3:
            raise ValueError("Многоугольник должен иметь минимум 3 вершины.")
        
        self.vertices = list(vertices)
        n = len(self.vertices)

        # Проверяем отсутствие нулевых рёбер / совпадающих соседних вершин
        for i in range(n):
            if self.vertices[i] == self.vertices[(i + 1) % n]:
                raise ValueError("Многоугольник содержит нулевое ребро.")

        area = self._signed_area()

        # Отсекаем вырожденные многоугольники: площадь должна быть не равна нулю
        if area == 0.0:
            raise ValueError("Многоугольник вырожден: площадь равна нулю.")
        
        # Приводим вершины к порядку против часовой стрелки
        if self._signed_area() < 0:
            self.vertices.reverse()

        if not self._is_convex():
            raise ValueError("Заданный многоугольник не является выпуклым.")

    def _signed_area(self) -> float:
        """Вычисляет знаковую площадь (для определения ориентации)."""
        area = 0.0
        n = len(self.vertices)
        for i in range(n):
            x1, y1 = self.vertices[i]
            x2, y2 = self.vertices[(i + 1) % n]
            area += x1 * y2 - x2 * y1
        return area / 2.0

    def _cross_product(self, o: Point, a: Point, b: Point) -> float:
        """Векторное произведение векторов OA и OB."""
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def _is_convex(self) -> bool:
        """Проверяет выпуклость многоугольника.

        Многоугольник выпуклый тогда и только тогда, когда для каждого его
        ребра все остальные вершины лежат по одну сторону от прямой,
        содержащей это ребро. Поскольку вершины уже упорядочены против
        часовой стрелки, достаточно проверить, что векторное произведение
        (p2 - p1) x (p_j - p1) неотрицательно для всех вершин p_j.

        Returns:
            bool: True, если многоугольник выпуклый.
        """
        n = len(self.vertices)
        for i in range(n):
            p1 = self.vertices[i]
            p2 = self.vertices[(i + 1) % n]
            for j in range(n):
                if j == i or j == (i + 1) % n:
                    continue
                if self._cross_product(p1, p2, self.vertices[j]) < 0:
                    return False
        return True

    def area(self) -> float:
        """Вычисляет площадь многоугольника по формуле шнуровки.

        Returns:
            float: Площадь многоугольника.

        Examples:
            >>> poly = ConvexPolygon([(0, 0), (1, 0), (1, 1), (0, 1)])
            >>> poly.area()
            1.0
        """
        return abs(self._signed_area())

    def perimeter(self) -> float:
        """Вычисляет периметр многоугольника.

        Returns:
            float: Периметр многоугольника.

        Examples:
            >>> poly = ConvexPolygon([(0, 0), (1, 0), (1, 1), (0, 1)])
            >>> poly.perimeter()
            4.0
        """
        n = len(self.vertices)
        return sum(
            math.dist(self.vertices[i], self.vertices[(i + 1) % n])
            for i in range(n)
        )

    def contains(self, point: Point) -> bool:
        """Проверяет, находится ли точка внутри многоугольника.

        Args:
            point (Point): Координаты точки (x, y).

        Returns:
            bool: True, если точка внутри или на границе.

        Examples:
            >>> poly = ConvexPolygon([(0, 0), (1, 0), (1, 1), (0, 1)])
            >>> poly.contains((0.5, 0.5))
            True
            >>> poly.contains((2, 2))
            False
        """
        n = len(self.vertices)
        sign = 0
        for i in range(n):
            p1 = self.vertices[i]
            p2 = self.vertices[(i + 1) % n]
            cross = self._cross_product(p1, p2, point)
            
            if cross != 0:
                if sign == 0:
                    sign = 1 if cross > 0 else -1
                elif (cross > 0 and sign == -1) or (cross < 0 and sign == 1):
                    return False
        return True

    def triangulate(self) -> List[List[Point]]:
        """Выполняет триангуляцию выпуклого многоугольника.

        Returns:
            List[List[Point]]: Список треугольников, каждый из которых задан тремя точками.

        Examples:
            >>> poly = ConvexPolygon([(0, 0), (1, 0), (1, 1), (0, 1)])
            >>> triangles = poly.triangulate()
            >>> len(triangles)
            2
        """
        triangles = []
        v0 = self.vertices[0]
        for i in range(1, len(self.vertices) - 1):
            triangles.append([v0, self.vertices[i], self.vertices[i + 1]])
        return triangles

    def intersect(self, other: 'ConvexPolygon') -> Optional['ConvexPolygon']:
        """Находит пересечение двух выпуклых многоугольников.

        Использует алгоритм отсечения Сазерленда-Ходжмана.

        Args:
            other (ConvexPolygon): Другой выпуклый многоугольник.

        Returns:
            Optional[ConvexPolygon]: Новый многоугольник (пересечение) или None, если пересечения нет.
        """
        output_list = self.vertices[:]
        clip_poly = other.vertices

        def inside(p: Point, cp1: Point, cp2: Point) -> bool:
            return (cp2[0] - cp1[0]) * (p[1] - cp1[1]) - (cp2[1] - cp1[1]) * (p[0] - cp1[0]) >= 0

        def compute_intersection(cp1: Point, cp2: Point, s: Point, e: Point) -> Point:
            dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
            dp = (s[0] - e[0], s[1] - e[1])
            n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
            n2 = s[0] * e[1] - s[1] * e[0]
            n3 = 1.0 / (dc[0] * dp[1] - dc[1] * dp[0])
            return ((n1 * dp[0] - n2 * dc[0]) * n3, (n1 * dp[1] - n2 * dc[1]) * n3)

        for i in range(len(clip_poly)):
            cp1 = clip_poly[i]
            cp2 = clip_poly[(i + 1) % len(clip_poly)]
            input_list = output_list[:]
            output_list = []
            
            if not input_list:
                break
                
            s = input_list[-1]
            for e in input_list:
                if inside(e, cp1, cp2):
                    if not inside(s, cp1, cp2):
                        output_list.append(compute_intersection(cp1, cp2, s, e))
                    output_list.append(e)
                elif inside(s, cp1, cp2):
                    output_list.append(compute_intersection(cp1, cp2, s, e))
                s = e

        if len(output_list) < 3:
            return None
        
        try:
            return ConvexPolygon(output_list)
        except ValueError:
            # Если в результате пересечения получился невыпуклый многоугольник (например, из-за погрешности)
            return None


if __name__ == "__main__":
    # Пример использования
    print("=== Тестирование класса ConvexPolygon ===")
    
    # Создаем квадрат
    square = ConvexPolygon([(0, 0), (2, 0), (2, 2), (0, 2)])
    print(f"Квадрат: площадь={square.area()}, периметр={square.perimeter()}")
    
    # Проверка точки внутри
    print(f"Точка (1, 1) внутри квадрата? {square.contains((1, 1))}")
    print(f"Точка (3, 3) внутри квадрата? {square.contains((3, 3))}")
    
    # Триангуляция
    triangles = square.triangulate()
    print(f"Количество треугольников при триангуляции: {len(triangles)}")
    
    # Пересечение
    triangle = ConvexPolygon([(1, 1), (3, 1), (2, 3)])
    intersection = square.intersect(triangle)
    if intersection:
        print(f"Пересечение: площадь={intersection.area()}, вершины={intersection.vertices}")
    else:
        print("Пересечения нет.")

    # Проверка на невыпуклость (должно вызвать ошибку)
    try:
        non_convex = ConvexPolygon([(0, 0), (2, 0), (1, 1), (2, 2), (0, 2)])
    except ValueError as e:
        print(f"Ошибка при создании невыпуклого многоугольника: {e}")