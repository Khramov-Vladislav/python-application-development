# Задача №3. Декоратор для измерения времени и логирования (`timed_logged`)

## Задача

Реализовать универсальный декоратор, который:

- измеряет время выполнения функции (в миллисекундах);
- выводит в консоль имя функции, аргументы (`args`, `kwargs`), результат выполнения и затраченное время;
- при возникновении ошибки логирует её тип и сообщение, не скрывая само исключение (`raise`);
- корректно работает с любыми сигнатурами функций через `*args, **kwargs`;
- сохраняет оригинальные метаданные функции (`__name__`, `__doc__`) с помощью `functools.wraps`.

## Решение

Декоратор использует высокоточный счётчик `time.perf_counter()` для замера времени.

Ошибки перехватываются с помощью блока `try-except`, логируются и пробрасываются дальше наверх.

```python
import time
from functools import wraps


def timed_logged(func):
    """Декоратор, измеряющий время выполнения функции"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            print(f"Тип ошибки: {type(e).__name__}, Ошибка: {e}.")
            raise
        end = time.perf_counter()
        print(
            f"Имя функции: {func.__name__}, "
            f"аргументы: args={args}, kwargs={kwargs}, "
            f"результат: {result}, "
            f"время выполнения: {1000 * (end - start)} ms"
        )
        return result
    return wrapper


@timed_logged
def slow_sum(a, b, delay=0.5):
    """Суммирует два числа с искусственной задержкой."""
    time.sleep(delay)
    return a + b


if __name__ == "__main__":
    res = slow_sum(1, 2, delay=0.2)
```

## Запуск

Запустить программу:

```bash
python3 timed-logged.py
```

Пример вывода:

```text
Имя функции: slow_sum, аргументы: args=(1, 2), kwargs={'delay': 0.2}, результат: 3, время выполнения: 200.19992000015918 ms
```
