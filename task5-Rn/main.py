"""Демонстрация работы фабрики классов точек в R^n."""

from point_factory import make_point_class


def main() -> None:
    """Запускает набор демонстрационных проверок."""
    print("=== Тестирование make_point_class ===")

    # 1. Имя по умолчанию: Point2 для n=2.
    Point2 = make_point_class(2)
    p1 = Point2(1, 2)
    p2 = make_point_class(2)(3.5, -1.0)

    print(f"Имя класса для n=2 по умолчанию: {Point2.__name__}")
    print(f"p1.to_tuple() = {p1.to_tuple()}")
    print(f"p2.to_tuple() = {p2.to_tuple()}")
    print(f"Тот же класс для n=2: {type(p1) is type(p2)}")

    # 2. Пользовательское имя при первом создании класса.
    Vec3 = make_point_class(3, "Vec3")
    v = Vec3(1, 2, 3)
    print(f"Класс для n=3 с именем 'Vec3': {Vec3.__name__}")
    print(f"v.to_tuple() = {v.to_tuple()}")

    # 3. bool принимается, так как bool — подкласс int.
    p1.x0 = True
    print(f"После p1.x0 = True: p1.to_tuple() = {p1.to_tuple()}")
    p1.x0 = 10

    # 4. Валидация типа при присваивании.
    try:
        p1.x1 = "abc"
    except TypeError as e:
        print(f"Ошибка при p1.x1 = 'abc': {e}")

    # 5. Валидация типа в конструкторе.
    try:
        Point2(1, "abc")
    except TypeError as e:
        print(f"Ошибка типа при создании: {e}")

    # 6. Неверное число аргументов.
    try:
        Point2(1, 2, 3)
    except TypeError as e:
        print(f"Ошибка количества аргументов: {e}")

    # 7. Кэш по n: повторный вызов возвращает тот же класс.
    A = make_point_class(5)
    B = make_point_class(5)
    print(f"Кэш по n=5: {A is B}")

    # 8. Кэш привязан к n: повторный вызов с другим name игнорирует name.
    C = make_point_class(7)
    D = make_point_class(7, "CustomPoint7")
    print(f"Повторный вызов с другим name возвращает тот же класс: {C is D}")
    print(f"Имя закэшированного класса для n=7: {C.__name__}")

    # 9. Проверка неверного n.
    try:
        make_point_class(0)
    except ValueError as e:
        print(f"Ошибка n=0: {e}")

    # 10. Дескрипторы и координатные атрибуты.
    print(f"Дескриптор x0: {Point2.x0}")
    print(f"Атрибуты класса: {sorted(a for a in dir(Point2) if a.startswith('x'))}")


if __name__ == "__main__":
    main()