def find_boundary(direction: int) -> int:
    """
    Находит границу диапазона целых чисел в заданном направлении.

    :param direction: Направление поиска: -1 для левой границы, 1 для правой границы.
    :return: Последнее значение x, при котором id(x) == id(y) оставалось истинным.
    """

    x = 0
    y = 0

    while id(x) == id(y):
        x += direction
        y += direction

    return x - direction


print(f"Левая граница диапазона: {find_boundary(-1)}")
print(f"Правая граница диапазона: {find_boundary(1)}")
