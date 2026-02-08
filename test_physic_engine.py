import pytest
from decimal import Decimal, getcontext
from physic_engine import PhysicEngine
from object import Ball
from pytest import approx

getcontext().prec = 28


def test_update_ppm():
    ball1 = Ball("50", "10", ("5", "3"), ("0", "0"), ("1", "1"))
    ball2 = Ball("30", "5", ("-2", "4"), ("0", "0"), ("2", "2"))
    engine = PhysicEngine([ball1, ball2], ppm=50)
    engine.update_ppm(25)
    assert engine.ppm_dec == 25


def test_move_balls_3sec():
    ball1 = Ball("1", "1", ("1", "0"), ("0", "0"), ("-6", "-6"))
    ball2 = Ball("1", "1", ("0", "1"), ("0", "0"), ("-4", "-6"))
    ball3 = Ball("1", "1", ("1", "1"), ("0", "0"), ("-6", "-4"))
    engine = PhysicEngine([ball1, ball2, ball3], ppm=50)

    engine.move_balls(3.0)

    assert ball1.position == (Decimal("-3"), Decimal(-6))
    assert ball2.position == (Decimal(-4), Decimal("-3"))
    assert ball3.position == (Decimal("-3"), Decimal("-1"))


def test_normal_gravity_fall():
    ball = Ball(diameter="10", weight="1", position=("0", "0"),
                speed=("0", "0"), force=("0", "-9.81"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1.0)

    assert abs(ball.position[1] - Decimal("-4.905")) < Decimal("0.001")
    assert abs(ball.speed[1] - Decimal("-9.81")) < Decimal("0.001")


def test_normal_hit_stationary_ball():
    moving = Ball(diameter="10", weight="5", position=("0", "0"),
                  speed=("5", "0"), force=("0", "0"))
    static = Ball(diameter="10", weight="5", position=("2", "0"),
                  speed=("0", "0"), force=("0", "0"))
    engine = PhysicEngine([moving, static], ppm=50)

    engine.move_balls(1.0)

    assert abs(moving.speed[0]) < Decimal("0.01")
    assert abs(static.speed[0] - Decimal("5")) < Decimal("0.01")


def test_normal_diagonal_movement():
    ball = Ball(diameter="10", weight="1", position=("0", "0"),
                speed=("3", "4"), force=("0", "0"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1.5)

    assert abs(ball.position[0] - Decimal("4.5")) < Decimal("1e-10")
    assert abs(ball.position[1] - Decimal("6.0")) < Decimal("1e-10")


def test_nano_ball_vs_giant_cm():
    nano = Ball(diameter="1", weight="1", position=("0", "0"),
                speed=("10", "0"), force=("0", "0"))
    giant = Ball(diameter="100", weight="1000", position=("2", "0"),
                 speed=("0", "0"), force=("0", "0"))
    engine = PhysicEngine([nano, giant], ppm=50)

    engine.move_balls(1.0)
    assert nano.speed[0] < 0
    assert 0 <= giant.speed[0] < 1


def test_stacking_pyramid_cm():
    b1 = Ball(diameter="50", weight="10", position=("0", "-7.0"),
              speed=("0", "0"), force=("0", "-9.81"))
    b2 = Ball(diameter="50", weight="10", position=("0", "-6.0"),
              speed=("0", "0"), force=("0", "-9.81"))

    engine = PhysicEngine([b1, b2], ppm=50)
    engine.move_balls(2.0)
    dist = b2.position[1] - b1.position[1]
    assert dist >= Decimal("0.49")


def test_ccd_double_bounce_high_velocity():
    ball = Ball(diameter="5.7", weight="0.17", position=("0", "0"),
                speed=("343", "0"), force=("0", "0"))
    engine = PhysicEngine([ball], ppm=50)
    engine.move_balls(0.1)

    assert ball.speed[0] > 0
    assert abs(ball.position[0]) <= engine.width + engine.eps
    assert ball.position[0] > 0


def test_static_start_lag():
    ball = Ball("10", "1", ("0", "0"), ("1000", "0"), ("0", "0"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1)
    assert round(ball.position[0], 3) == Decimal("0.038")
    assert ball.position[1] == Decimal("0")


def test_move_balls_precision():
    ball1 = Ball("1", "1", ("0.01", "0.02"), ("0", "0"), ("-1", "-1"))
    ball2 = Ball("1", "1", ("-0.02", "0.01"), ("0", "0"), ("1", "1"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    engine.move_balls(0.2)

    assert ball1.position == (Decimal("-0.998"), Decimal("-0.996"))
    assert ball2.position == (Decimal("0.996"), Decimal("1.002"))


def test_simultaneous_three_ball_collision():
    left = Ball("100", "1", position=("-2", "0"), speed=("2", "0"),
                force=("0", "0"))
    mid = Ball("100", "1", position=("0", "0"), speed=("0", "0"),
               force=("0", "0"))
    right = Ball("100", "1", position=("2", "0"), speed=("-2", "0"),
                 force=("0", "0"))

    engine = PhysicEngine([left, mid, right], ppm=50)
    engine.move_balls(Decimal("1.0"))

    eps = Decimal("0.0001")
    assert abs(left.speed[0] - Decimal("-2")) < eps
    assert abs(right.speed[0] - Decimal("2")) < eps
    assert abs(mid.speed[0]) < eps
    dist_lm = abs(left.position[0] - mid.position[0])
    assert dist_lm >= Decimal("1.0") - eps


def test_move_balls_basic():
    ball1 = Ball("50", "10", ("5", "3"), ("0", "0"), ("1", "1"))
    ball2 = Ball("30", "5", ("-2", "4"), ("0", "0"), ("2", "2"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    engine.move_balls(1)

    assert ball1.position[0] == Decimal('1') + Decimal('5')
    assert ball1.position[1] == Decimal('1') + Decimal('3')
    assert ball2.position[0] == Decimal('2') + Decimal('-2')
    assert ball2.position[1] == Decimal('2') + Decimal('4')


def test_move_balls_very_fast():
    ball = Ball("20", "1", ("-7", "0"), ("20000", "0"), ("0", "0"))
    engine = PhysicEngine([ball], ppm=50)
    engine.move_balls(0.0007)
    assert -engine.width <= ball.position[0] <= engine.width
    assert ball.speed[0] > 0


def test_move_balls_no_balls():
    balls = []
    engine = PhysicEngine(balls, ppm=50)
    engine.move_balls(1.0)
    assert len(balls) == 0


def test_collision_detection_touching():
    ball1 = Ball(diameter="10", weight="10", position=("0", "0"),
                 speed=("0", "0"), force=("0", "0"))
    ball2 = Ball(diameter="10", weight="10", position=("0.1", "0"),
                 speed=("0", "0"), force=("0", "0"))

    dx = ball1.position[0] - ball2.position[0]
    dy = ball1.position[1] - ball2.position[1]
    distance = (dx**2 + dy**2).sqrt()
    radius_sum = (ball1.diameter + ball2.diameter) / Decimal('2')

    assert distance == radius_sum


def test_collision_detection_not_touching():
    ball1 = Ball(diameter="0.1", weight="10", position=("0", "0"),
                 speed=("0", "0"), force=("0", "0"))
    ball2 = Ball(diameter="0.1", weight="10", position=("0.5", "0"),
                 speed=("0", "0"), force=("0", "0"))

    dx = ball1.position[0] - ball2.position[0]
    dy = ball1.position[1] - ball2.position[1]
    distance = (dx**2 + dy**2).sqrt()
    radius_sum = (ball1.diameter + ball2.diameter) / Decimal('2')
    assert distance > radius_sum


def test_wall_collision_right():
    ball = Ball("10", "10", ("1", "0"), ("0", "0"), ("7.5", "0"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1)
    assert ball.speed[0] < Decimal('0')
    assert ball.speed[1] == Decimal('0')
    assert ball.speed[0] == Decimal('-1')
    assert ball.position[0] == Decimal('7.4')
    assert abs(ball.position[0]) <= engine.width


def test_wall_collision_left():
    ball = Ball("10", "10", ("-1", "0"), ("0", "0"), ("-7.5", "0"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1.0)
    assert ball.speed[0] == Decimal('1')
    assert ball.speed[1] == Decimal('0')
    assert ball.position[0] == Decimal('-7.4')
    assert abs(ball.position[0]) <= engine.width


def test_wall_collision_top():
    ball = Ball("10", "10", ("0", "1"), ("0", "0"), ("0", "7.5"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1.0)
    assert ball.speed[1] == Decimal('-1')
    assert ball.speed[0] == Decimal('0')
    assert ball.position[1] == Decimal('7.4')
    assert abs(ball.position[1]) <= engine.height


def test_wall_collision_bottom():
    ball = Ball("10", "10", ("0", "-1"), ("0", "0"), ("0", "-7.5"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1.0)
    assert ball.speed[1] == Decimal('1')
    assert ball.speed[0] == Decimal('0')
    assert ball.position[1] == Decimal('-7.4')
    assert abs(ball.position[1]) <= engine.height


def test_corner_double_bounce():
    ball = Ball(weight="1", diameter="20", speed=("2", "1"),
                position=("7.0", "7.5"))
    engine = PhysicEngine([ball], ppm=50)
    engine.move_balls(1.0)

    assert ball.speed[0] == Decimal('-2')
    assert ball.speed[1] == Decimal('-1')
    assert ball.position[0] == Decimal('6.8')
    assert ball.position[1] == Decimal('7.3')
    assert abs(ball.position[0]) + Decimal('0.1') <= Decimal('8.0')
    assert abs(ball.position[1]) + Decimal('0.1') <= Decimal('8.0')


def test_ball_collision_head_on():
    ball1 = Ball("0.1", "10", position=("-1", "0"), speed=("1", "0"),
                 force=("0", "0"))
    ball2 = Ball("0.1", "10", position=("1", "0"), speed=("-1", "0"),
                 force=("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    engine.move_balls(2.0)

    assert ball1.speed[0] == Decimal('-1')
    assert ball2.speed[0] == Decimal('1')
    assert ball1.position[0] == -ball2.position[0]


def test_ball_collision_different_masses():
    ball1 = Ball("10", "100", position=("-1", "0"), speed=("1", "0"),
                 force=("0", "0"))
    ball2 = Ball("10", "10", position=("1", "0"), speed=("-1", "0"),
                 force=("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)
    initial_speed = ball2.speed[0]
    engine.move_balls(1.5)

    assert ball1.speed[0] < Decimal('1.0')
    assert ball2.speed[0] > initial_speed


def test_momentum_conservation():
    ball1 = Ball("0.1", "15", position=("-0.5", "0"), speed=("2", "0"),
                 force=("0", "0"))
    ball2 = Ball("0.1", "10", position=("0.5", "0"), speed=("0.5", "0"),
                 force=("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    m1, m2 = ball1.weight, ball2.weight
    initial_p = m1 * ball1.speed[0] + m2 * ball2.speed[0]

    engine.move_balls(1.0)
    final_p = m1 * ball1.speed[0] + m2 * ball2.speed[0]

    assert abs(initial_p - final_p) < Decimal('1e-15')


def test_energy_conservation_elastic():
    ball1 = Ball(diameter="0.1", weight="10", position=("-1", "0"),
                 speed=("2", "0"), force=("0", "0"))
    ball2 = Ball(diameter="0.1", weight="10", position=("1", "0"),
                 speed=("-1", "0"), force=("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    def calc_energy(b1, b2):
        e1 = Decimal('0.5') * b1.weight * (b1.speed[0]**2 + b1.speed[1]**2)
        e2 = Decimal('0.5') * b2.weight * (b2.speed[0]**2 + b2.speed[1]**2)
        return e1 + e2

    initial_e = calc_energy(ball1, ball2)
    engine.move_balls(2.0)
    final_e = calc_energy(ball1, ball2)

    assert abs(initial_e - final_e) < Decimal('1e-15')


def test_zero_speed():
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("1", "1"))
    engine = PhysicEngine([ball], ppm=50)

    initial_pos = ball.position
    engine.move_balls(1.0)

    assert ball.position == initial_pos


def test_negative_speed():
    ball = Ball("10", "10", ("-1", "-2"), ("0", "0"), ("1", "1"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(1.0)

    assert ball.position[0] < Decimal('1')
    assert ball.position[1] < Decimal('1')


def test_collision_same_position():
    ball1 = Ball("10", "10", ("1", "0"), ("0", "0"), ("0", "0"))
    ball2 = Ball("10", "10", ("-1", "0"), ("0", "0"), ("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    try:
        engine.ball_crash(ball1, ball2)
    except ZeroDivisionError:
        pytest.fail("ball_crash raised ZeroDivisionError for same position")


def test_multiple_collisions():
    ball1 = Ball("10", "10", ("1", "0"), ("0", "0"), ("-1", "0"))
    ball2 = Ball("10", "10", ("0", "0"), ("0", "0"), ("0", "0"))
    ball3 = Ball("10", "10", ("-1", "0"), ("0", "0"), ("1", "0"))
    engine = PhysicEngine([ball1, ball2, ball3], ppm=50)

    for _ in range(20):
        engine.move_balls(0.1)


def test_anti_stick_separation():
    ball1 = Ball("20", "10", ("0", "0"), ("0", "0"), ("0", "0"))
    ball2 = Ball("20", "10", ("0", "0"), ("0", "0"), ("0.01", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    initial_distance = ((ball1.position[0] - ball2.position[0])**2 +
                        (ball1.position[1] - ball2.position[1])**2).sqrt()
    engine.anti_stick(ball1, ball2)
    final_distance = ((ball1.position[0] - ball2.position[0])**2 +
                      (ball1.position[1] - ball2.position[1])**2).sqrt()

    assert final_distance >= initial_distance


def test_collision_angle_calculated():
    ball1 = Ball(diameter="10", weight="10", speed=("1", "0"),
                 position=("-0.2", "0"))
    ball2 = Ball(diameter="10", weight="10", speed=("0", "0"),
                 position=("0", "0.08"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    engine.move_balls(0.2)

    assert ball1.speed[0] == Decimal('0.64')
    assert ball1.speed[1] == Decimal('-0.48')
    assert ball2.speed[0] == Decimal('0.36')
    assert ball2.speed[1] == Decimal('0.48')
    assert ball1.position[0] == Decimal('-0.0216')
    assert ball1.position[1] == Decimal('-0.0288')
    assert ball2.position[0] == Decimal('0.0216')
    assert ball2.position[1] == Decimal('0.1088')


def test_precision_decimal():
    ball = Ball("10", "10", ("1.23456789", "2.34567890"),
                ("0", "0"), ("3.45678901", "4.56789012"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(Decimal('0.123456789'))

    assert isinstance(ball.position[0], Decimal)
    assert isinstance(ball.speed[0], Decimal)


def test_collision_angle_fixed_positions():
    ball1 = Ball(diameter="10", weight="10", speed=("1", "0"),
                 position=("-1", "0"))
    ball2 = Ball(diameter="10", weight="10", speed=("0.5", "1"),
                 position=("-0.5", "-1"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    engine.move_balls(1.1)

    tolerance = Decimal('1e-15')
    assert ball1.speed[0] == approx(Decimal('0.5'), abs=tolerance)
    assert ball1.speed[1] == approx(Decimal('1'), abs=tolerance)
    assert ball2.speed[0] == approx(Decimal('1'), abs=tolerance)
    assert ball2.speed[1] == approx(Decimal('0'), abs=tolerance)

    dx = ball1.position[0] - ball2.position[0]
    dy = ball1.position[1] - ball2.position[1]
    distance = (dx**2 + dy**2).sqrt()
    assert distance > Decimal('0.1')


def test_cannonball_ccd_tunneling(monkeypatch):
    ball = Ball("20", "10", position=("0", "0"),
                speed=("100000", "0"), force=("0", "0"))
    engine = PhysicEngine([ball], ppm=50)

    monkeypatch.setattr(engine, "max_iterations", 500)
    engine.move_balls(0.016)
    assert ball.speed[0] < 0
    assert abs(ball.position[0]) <= engine.width
    assert ball.position[0] < engine.width


def test_hydraulic_press_stability():
    small_ball = Ball("0.2", "1", position=("0", "-7.9"),
                      speed=("0", "0"), force=("0", "-100"))
    huge_ball = Ball("2.0", "1000000000", position=("0", "-6.8"),
                     speed=("0", "-1000"), force=("0", "-1000000000"))
    engine = PhysicEngine([small_ball, huge_ball], ppm=50)

    for _ in range(5):
        engine.move_balls(0.016)

    min_y = -engine.height + (small_ball.diameter / Decimal('2'))
    assert small_ball.position[1] >= min_y - engine.eps
    assert small_ball.position[1] < huge_ball.position[1]


def test_ultra_tiny_delta_precision():
    ball = Ball("0.2", "10", position=("0", "0"),
                speed=("1", "1"), force=("10", "10"))
    engine = PhysicEngine([ball], ppm=50)

    tiny_delta = Decimal('0.000000000001')
    engine.move_balls(tiny_delta)

    assert isinstance(ball.position[0], Decimal)


def test_atomic_billiard_mass_ratio():
    atom = Ball("0.1", "0.000001", position=("-1", "0"),
                speed=("10", "0"), force=("0", "0"))
    planet = Ball("1.0", "1000000", position=("0", "0"),
                  speed=("0", "0"), force=("0", "0"))
    engine = PhysicEngine([atom, planet], ppm=50)

    engine.move_balls(0.5)

    assert atom.speed[0] < 0
    assert abs(atom.speed[0]) > Decimal('9.9')
    assert 0 < planet.speed[0] < Decimal('0.0001')


def test_corner_infinite_loop_trap():
    ball = Ball("0.2", "10", position=("7.89", "7.89"),
                speed=("10", "10"), force=("100", "100"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(0.1)

    assert ball.position[0] <= engine.width
    assert ball.position[1] <= engine.height
    assert ball.speed[0] != 0


def test_exact_head_on_collision_velocity_swap():
    ball1 = Ball("10", "10", speed=("1", "0"), position=("-1", "0"),
                 force=("0", "0"))
    ball2 = Ball("10", "10", speed=("-1", "0"), position=("1", "0"),
                 force=("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    engine.move_balls(2.0)

    assert ball1.speed[0] == Decimal('-1')
    assert ball1.speed[1] == Decimal('0')
    assert ball2.speed[0] == Decimal('1')
    assert ball2.speed[1] == Decimal('0')


def test_collision_dot_product_logic():
    ball1_approach = Ball("10", "10", speed=("1", "0"),
                          position=("-0.5", "0"), force=("0", "0"))
    ball2_approach = Ball("10", "10", speed=("-1", "0"),
                          position=("0.5", "0"), force=("0", "0"))
    engine1 = PhysicEngine([ball1_approach, ball2_approach], ppm=50)

    initial_speed1 = ball1_approach.speed[0]
    initial_speed2 = ball2_approach.speed[0]

    engine1.move_balls(1.0)

    assert ball1_approach.speed[0] != initial_speed1
    assert ball2_approach.speed[0] != initial_speed2

    ball1_separate = Ball("10", "10", speed=("-1", "0"),
                          position=("-3", "0"), force=("0", "0"))
    ball2_separate = Ball("10", "10", speed=("1", "0"),
                          position=("3", "0"), force=("0", "0"))
    engine2 = PhysicEngine([ball1_separate, ball2_separate], ppm=50)

    engine2.move_balls(0.5)

    dx = ball1_separate.position[0] - ball2_separate.position[0]
    dy = ball1_separate.position[1] - ball2_separate.position[1]
    distance = (dx**2 + dy**2).sqrt()
    radius_sum = (ball1_separate.diameter + ball2_separate.diameter) / 2
    assert distance > radius_sum


def test_momentum_conservation_precise():
    ball1 = Ball("10", "15", speed=("2.5", "1.3"), position=("-0.5", "0"),
                 force=("0", "0"))
    ball2 = Ball("10", "25", speed=("-1.2", "0.8"), position=("0.5", "0"),
                 force=("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    m1, m2 = ball1.weight, ball2.weight
    initial_px = m1 * ball1.speed[0] + m2 * ball2.speed[0]
    initial_py = m1 * ball1.speed[1] + m2 * ball2.speed[1]

    engine.move_balls(1.5)

    final_px = m1 * ball1.speed[0] + m2 * ball2.speed[0]
    final_py = m1 * ball1.speed[1] + m2 * ball2.speed[1]

    tolerance = Decimal('1e-20')
    assert abs(initial_px - final_px) < tolerance
    assert abs(initial_py - final_py) < tolerance


def test_energy_conservation_precise():
    ball1 = Ball("10", "10", speed=("3.14159", "2.71828"),
                 position=("-1", "0"), force=("0", "0"))
    ball2 = Ball("10", "10", speed=("-1.41421", "1.73205"),
                 position=("1", "0"), force=("0", "0"))
    engine = PhysicEngine([ball1, ball2], ppm=50)

    def kinetic_energy(ball):
        v_sq = ball.speed[0]**2 + ball.speed[1]**2
        return Decimal('0.5') * ball.weight * v_sq

    initial_energy = kinetic_energy(ball1) + kinetic_energy(ball2)
    engine.move_balls(2.0)
    final_energy = kinetic_energy(ball1) + kinetic_energy(ball2)

    tolerance = Decimal('1e-15')
    assert abs(initial_energy - final_energy) < tolerance


def test_wall_bounce_position_correction():
    ball = Ball("10", "10", speed=("5", "0"), position=("7.5", "0"),
                force=("0", "0"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(0.2)
    expected_max_x = engine.width - (ball.diameter / Decimal('2'))
    assert abs(ball.position[0]) <= expected_max_x + engine.eps


def test_multiple_rapid_collisions():
    balls = []
    for i in range(5):
        pos_x = Decimal(str(i * 0.3 - 0.6))
        speed_x = Decimal('1') if i < 2 else Decimal('-1')
        ball = Ball("10", "10", speed=(str(speed_x), "0"),
                    position=(str(pos_x), "0"), force=("0", "0"))
        balls.append(ball)

    engine = PhysicEngine(balls, ppm=50)

    for step in range(10):
        engine.move_balls(0.1)
        for ball in balls:
            r = ball.diameter / Decimal('2')
            assert abs(ball.position[0]) + r <= engine.width + engine.eps
            assert abs(ball.position[1]) + r <= engine.height + engine.eps


def test_collision_at_exact_touching_distance():
    ball1 = Ball("10", "10", speed=("1", "0"), position=("0", "0"),
                 force=("0", "0"))
    ball2 = Ball("10", "10", speed=("-1", "0"), position=("0.1", "0"),
                 force=("0", "0"))

    dx = ball2.position[0] - ball1.position[0]
    distance = abs(dx)
    radius_sum = (ball1.diameter + ball2.diameter) / Decimal('2')
    assert distance == radius_sum

    engine = PhysicEngine([ball1, ball2], ppm=50)
    engine.move_balls(0.01)

    new_distance = abs(ball2.position[0] - ball1.position[0])
    assert new_distance >= radius_sum - engine.eps


def test_anti_stick_mass_proportionality():
    heavy = Ball("10", "100", speed=("0", "0"), position=("0", "0"),
                 force=("0", "0"))
    light = Ball("10", "1", speed=("0", "0"), position=("0.05", "0"),
                 force=("0", "0"))

    initial_heavy_pos = heavy.position[0]
    initial_light_pos = light.position[0]

    engine = PhysicEngine([heavy, light], ppm=50)
    engine.anti_stick(heavy, light)

    heavy_move = abs(heavy.position[0] - initial_heavy_pos)
    light_move = abs(light.position[0] - initial_light_pos)

    assert light_move > heavy_move
    distance = abs(heavy.position[0] - light.position[0])
    radius_sum = (heavy.diameter + light.diameter) / Decimal('2')
    assert distance >= radius_sum - engine.eps


def test_zero_velocity_collision():
    stationary = Ball("10", "10", speed=("0", "0"), position=("0", "0"),
                      force=("0", "0"))
    moving = Ball("10", "10", speed=("2", "0"), position=("-0.5", "0"),
                  force=("0", "0"))

    engine = PhysicEngine([stationary, moving], ppm=50)
    engine.move_balls(0.5)

    assert stationary.speed[0] > Decimal('0')
    assert moving.speed[0] < Decimal('2')


def test_perpendicular_collision():
    ball1 = Ball("0.1", "10", speed=("2", "0"), position=("-0.2", "0"))
    ball2 = Ball("0.1", "10", speed=("0", "2"), position=("0", "-0.2"))

    engine = PhysicEngine([ball1, ball2], ppm=50)
    engine.move_balls(0.2)

    assert ball1.speed[0] != 2 or ball1.speed[1] != 0
    assert ball2.speed[0] != 0 or ball2.speed[1] != 2


def test_glancing_collision():
    ball1 = Ball("10", "10", speed=("1", "0.1"),
                 position=("-0.15", "0.08"), force=("0", "0"))
    ball2 = Ball("10", "10", speed=("0", "0"), position=("0", "0"),
                 force=("0", "0"))

    engine = PhysicEngine([ball1, ball2], ppm=50)
    engine.move_balls(0.2)

    distance = ((ball1.position[0] - ball2.position[0])**2 +
                (ball1.position[1] - ball2.position[1])**2).sqrt()
    radius_sum = (ball1.diameter + ball2.diameter) / Decimal('2')

    assert distance >= radius_sum - engine.eps


def test_iteration_limit_protection():
    ball = Ball("10", "10", speed=("100", "100"), position=("7.9", "7.9"),
                force=("1000", "1000"))
    engine = PhysicEngine([ball], ppm=50)
    engine.move_balls(0.1)

    r = ball.diameter / Decimal('2')
    assert abs(ball.position[0]) + r <= engine.width + engine.eps
    assert abs(ball.position[1]) + r <= engine.height + engine.eps


def test_epsilon_threshold_behavior():
    ball = Ball("10", "10", speed=("0.0000001", "0"), position=("0", "0"),
                force=("0", "0"))
    engine = PhysicEngine([ball], ppm=50)

    tiny_delta = engine.eps / Decimal('10')
    initial_pos = ball.position[0]
    engine.move_balls(tiny_delta)

    assert isinstance(ball.position[0], Decimal)
    assert abs(ball.position[0] - initial_pos) <= tiny_delta * Decimal('2')


def test_conservation_laws_comprehensive():
    ball1 = Ball("10", "20", speed=("3", "1"), position=("-1", "-0.5"),
                 force=("0", "0"))
    ball2 = Ball("10", "15", speed=("-2", "2"), position=("1", "0.5"),
                 force=("0", "0"))
    ball3 = Ball("10", "25", speed=("1", "-1.5"), position=("0", "1"),
                 force=("0", "0"))

    engine = PhysicEngine([ball1, ball2, ball3], ppm=50)

    def total_momentum(balls):
        px = sum(b.weight * b.speed[0] for b in balls)
        py = sum(b.weight * b.speed[1] for b in balls)
        return px, py

    def total_energy(balls):
        return sum(Decimal('0.5') * b.weight * (b.speed[0]**2 + b.speed[1]**2)
                   for b in balls)

    initial_px, initial_py = total_momentum([ball1, ball2, ball3])
    initial_energy = total_energy([ball1, ball2, ball3])

    engine.move_balls(2.0)

    final_px, final_py = total_momentum([ball1, ball2, ball3])
    final_energy = total_energy([ball1, ball2, ball3])

    tolerance = Decimal('1e-12')
    assert abs(initial_px - final_px) < tolerance
    assert abs(initial_py - final_py) < tolerance
    assert abs(initial_energy - final_energy) < tolerance


def test_ball_prediction_edge_case_cm():
    b1 = Ball(weight=Decimal("1"), diameter=Decimal("2"),
              position=(Decimal("0"), Decimal("0")),
              speed=(Decimal("500"), Decimal("0")),
              force=(Decimal("0"), Decimal("0")))
    b2 = Ball(weight=Decimal("1"), diameter=Decimal("2"),
              position=(Decimal("1.9999"), Decimal("0")),
              speed=(Decimal("0"), Decimal("0")),
              force=(Decimal("0"), Decimal("0")))

    engine = PhysicEngine([b1, b2], ppm=1)

    t, hit = engine.ball_prediction(b1, b2)

    assert hit is True
    assert t >= Decimal("0")
    assert t < Decimal("0.01")


def test_chaotic_billiard_gravity_fixed():
    ball1 = Ball(diameter="0.2", weight="1", position=("0", "1"),
                 speed=("2", "0"), force=("0", "-9.81"))
    ball2 = Ball(diameter="0.3", weight="3", position=("-0.5", "2"),
                 speed=("-1", "0.5"), force=("0", "-9.81"))
    ball3 = Ball(diameter="0.1", weight="0.5", position=("0.3", "3"),
                 speed=("0.5", "-0.2"), force=("0", "-9.81"))

    balls = [ball1, ball2, ball3]
    engine = PhysicEngine(balls, ppm=50)

    engine.move_balls(Decimal("2.0"))
    for b in balls:
        r = b.diameter / Decimal('2')
        assert abs(b.position[0]) + r <= engine.width + engine.eps
        assert abs(b.position[1]) + r <= engine.height + engine.eps


def test_ccd_high_velocity_tunneling():
    ball = Ball(diameter="0.5", weight="1", position=("0", "0"),
                speed=("10000", "500"), force=("0", "0"))
    engine = PhysicEngine([ball], ppm=50)

    engine.move_balls(Decimal("0.01"))

    r = ball.diameter / Decimal('2')
    assert abs(ball.position[0]) + r <= engine.width + engine.eps
    assert abs(ball.position[1]) + r <= engine.height + engine.eps
