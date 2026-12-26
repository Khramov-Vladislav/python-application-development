import time
from functools import wraps

def timed_logged(func):
    """Декоратор, измеряющий время выполнения функции и логирующий исключения"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            print(f"Тип ошибки: {type(e).__name__}, Ошибка: {e}.")
            raise
        end = time.perf_counter()
        print(f"Имя функции: {func.__name__}, аргументы: args={args}, kwargs={kwargs}, реузльтат: {result}, время выполнения: {1000 * (end - start)} ms")
        return result
    return wrapper

@timed_logged
def slow_sum(a, b, delay=0.5):
    """Суммирует два числа с искусственной задержкой."""
    time.sleep(delay)
    return a + b

if __name__ == "__main__":
    res = slow_sum(1, 2, delay=0.2)