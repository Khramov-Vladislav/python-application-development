import math

import pytest

from quaternion import Quaternion

Angle_45 = math.sqrt(2) / 2


def test_add() -> None:
    q = Quaternion(1.0, (2.0, 3.0, 4.0)) + Quaternion(5.0, (6.0, 7.0, 8.0))
    assert q.scalar == pytest.approx(6.0)
    assert q.vector == pytest.approx((8.0, 10.0, 12.0))


def test_mul() -> None:
    q = Quaternion(1.0, (2.0, 3.0, 4.0)) * Quaternion(5.0, (6.0, 7.0, 8.0))
    assert q.scalar == pytest.approx(-60.0)
    assert q.vector == pytest.approx((12.0, 30.0, 24.0))

    i = Quaternion(0.0, (1.0, 0.0, 0.0))
    j = Quaternion(0.0, (0.0, 1.0, 0.0))
    assert (i * j).vector == pytest.approx((0.0, 0.0, 1.0))
    assert (j * i).vector == pytest.approx((0.0, 0.0, -1.0))


def test_conjugate() -> None:
    q = Quaternion(1.0, (2.0, 3.0, 4.0)).conjugate()
    assert q.scalar == pytest.approx(1.0)
    assert q.vector == pytest.approx((-2.0, -3.0, -4.0))


def test_norm() -> None:
    assert Quaternion(1.0, (2.0, 3.0, 4.0)).norm() == pytest.approx(math.sqrt(30))
    assert Quaternion(1.0, (0.0, 0.0, 0.0)).norm() == pytest.approx(1.0)
    assert Quaternion(0.0, (3.0, 4.0, 0.0)).norm() == pytest.approx(5.0)


def test_rotate_z_90() -> None:
    q = Quaternion(Angle_45, (0.0, 0.0, Angle_45))
    assert q.rotate((1.0, 0.0, 0.0)) == pytest.approx((0.0, 1.0, 0.0))


def test_rotate_non_unit() -> None:
    q = Quaternion(2 * Angle_45, (0.0, 0.0, 2 * Angle_45))
    assert q.rotate((1.0, 0.0, 0.0)) == pytest.approx((0.0, 1.0, 0.0))


def test_rotate_composition() -> None:
    qz = Quaternion(Angle_45, (0.0, 0.0, Angle_45))
    qx = Quaternion(Angle_45, (Angle_45, 0.0, 0.0))
    v = (1.0, 0.0, 0.0)

    step_by_step = qx.rotate(qz.rotate(v))
    combined = (qx * qz).rotate(v)

    assert step_by_step == pytest.approx((0.0, 0.0, 1.0))
    assert combined == pytest.approx(step_by_step)
    assert (qz * qx).rotate(v) == pytest.approx((0.0, 1.0, 0.0))


def test_rotate_identity() -> None:
    q = Quaternion(1.0, (0.0, 0.0, 0.0))
    assert q.rotate((1.0, 2.0, 3.0)) == pytest.approx((1.0, 2.0, 3.0))


def test_inverse() -> None:
    q = Quaternion(1.0, (2.0, 3.0, 4.0))
    p = q * q.inverse()
    assert p.scalar == pytest.approx(1.0)
    assert p.vector == pytest.approx((0.0, 0.0, 0.0))


def test_inverse_is_cached() -> None:
    q = Quaternion(1.0, (2.0, 3.0, 4.0))
    assert q.inverse() is q.inverse()


def test_rotate_zero_quaternion() -> None:
    with pytest.raises(ValueError):
        Quaternion(0.0, (0.0, 0.0, 0.0)).rotate((1.0, 2.0, 3.0))