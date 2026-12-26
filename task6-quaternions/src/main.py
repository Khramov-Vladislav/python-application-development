import math

from quaternion import Quaternion

def main() -> None:
    # поворот на 90° вокруг оси z: (cos(θ/2), sin(θ/2) * ось)
    angle = math.pi / 2
    q = Quaternion(math.cos(angle / 2), (0.0, 0.0, math.sin(angle / 2)))

    v = (1.0, 0.0, 0.0)
    result = q.rotate(v)

    print("norm:", q.norm())                       # ~1.0
    print("rotated:", tuple(round(c, 6) for c in result))  # (0.0, 1.0, 0.0)


if __name__ == "__main__":
    main()