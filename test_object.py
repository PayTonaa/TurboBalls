from object import Ball, NegativeInput, InputError
import pytest
from decimal import Decimal


def test_common():
    """Test basic ball initialization with valid inputs."""
    ball = Ball("10", "5", ("2", "3"), ("0", "0"), ("0", "0"))
    assert ball.diameter == Decimal("0.1")
    assert ball.weight == Decimal("5")
    assert ball.speed == (Decimal("2"), Decimal("3"))
    assert ball.force == (Decimal("0"), Decimal("0"))
    assert ball.position == (Decimal("0"), Decimal("0"))


def test_string_a():
    """Test that invalid string input raises InputError."""
    with pytest.raises(InputError):
        Ball("a", "5", ("2", "3"), ("0", "0"), ("0", "0"))


def test_negative_input_diameter():
    """Test that negative diameter raises NegativeInput."""
    with pytest.raises(NegativeInput):
        Ball("-5", "2", ("2", "3"), ("0", "0"), ("0", "0"))


def test_negative_input_weight():
    """Test that negative weight raises NegativeInput."""
    with pytest.raises(NegativeInput):
        Ball("5", "-2", ("2", "3"), ("0", "0"), ("0", "0"))


def test_zero_diameter():
    """Test that zero diameter raises NegativeInput."""
    with pytest.raises(NegativeInput):
        Ball("0", "5", ("2", "3"), ("0", "0"), ("0", "0"))


def test_zero_weight():
    """Test that zero weight raises NegativeInput."""
    with pytest.raises(NegativeInput):
        Ball("10", "0", ("2", "3"), ("0", "0"), ("0", "0"))


def test_ball_speed_precision():
    """Test that speed maintains Decimal precision."""
    ball = Ball("10", "5", ("2", "3.255932123"),
                ("25.2432", "0"), ("0", "0"))
    assert ball.speed[1] == Decimal("3.255932123")
    assert isinstance(ball.speed[1], Decimal)


def test_ball_position_initialization():
    """Test position initialization."""
    ball = Ball("10", "5", ("2", "3"), ("0", "0"), ("1", "1"))
    assert ball.position == (Decimal("1"), Decimal("1"))


def test_ball_force_initialization():
    """Test force initialization."""
    ball = Ball("10", "5", ("2", "3"), ("4", "5"), ("0", "0"))
    assert ball.force == (Decimal("4"), Decimal("5"))


def test_ball_speed_type():
    """Test that speed components are Decimal type."""
    ball = Ball("10", "5", ("2.5", "3.5"), ("0", "0"), ("0", "0"))
    assert isinstance(ball.speed[0], Decimal)
    assert isinstance(ball.speed[1], Decimal)


def test_ball_diameter_conversion():
    """Test diameter conversion from centimeters to meters."""
    ball = Ball("100", "5", ("2", "3"), ("0", "0"), ("0", "0"))
    assert ball.diameter == Decimal("1.0")


def test_ball_speed_empty_tuple():
    """Test that empty tuple for speed raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "5", (), ("0", "0"), ("0", "0"))


def test_ball_force_empty_tuple():
    """Test that empty tuple for force raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "5", ("2", "3"), (), ("0", "0"))


def test_ball_position_empty_tuple():
    """Test that empty tuple for position raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "5", ("2", "3"), ("0", "0"), ())


def test_ball_speed_single_element_tuple():
    """Test that single element tuple for speed raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "5", (0,), ("0", "0"), ("0", "0"))


def test_ball_force_single_element_tuple():
    """Test that single element tuple for force raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "5", ("2", "3"), (0,), ("0", "0"))


def test_ball_position_single_element_tuple():
    """Test that single element tuple for position raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "5", ("2", "3"), ("0", "0"), (0,))


def test_acceleration_zero():
    """Test acceleration calculation with zero force."""
    ball = Ball("10", "5", ("2", "3"), ("0", "0"), ("0", "0"))
    assert ball.acceleration == (Decimal("0"), Decimal("0"))
    assert isinstance(ball.acceleration[0], Decimal)
    assert isinstance(ball.acceleration[1], Decimal)


def test_acceleration_one():
    """Test acceleration calculation: a = F/m = 5/5 = 1."""
    ball = Ball("10", "5", ("2", "3"), ("5", "5"), ("0", "0"))
    assert ball.acceleration == (Decimal("1"), Decimal("1"))
    assert isinstance(ball.acceleration[0], Decimal)


def test_acceleration_different_decimal():
    """Test acceleration with different decimal values."""
    ball = Ball("10", "5", ("2", "3"), ("10", "0.2"), ("0", "0"))
    assert ball.acceleration == (Decimal("2"), Decimal("0.04"))


def test_diameter_setter():
    """Test diameter setter converts from cm to meters."""
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"))
    assert ball.diameter == Decimal("1.0")
    ball.diameter = "200"
    assert ball.diameter == Decimal("2.0")


def test_weight_setter_recalculates_acceleration():
    """Test that changing weight recalculates acceleration."""
    ball = Ball("10", "10", ("0", "0"), ("20", "10"), ("0", "0"))
    initial_acc = ball.acceleration
    assert initial_acc == (Decimal("2"), Decimal("1"))

    # Change weight, acceleration should update
    ball.weight = "20"
    new_acc = ball.acceleration
    assert new_acc == (Decimal("1"), Decimal("0.5"))
    assert new_acc != initial_acc


def test_force_setter_recalculates_acceleration():
    """Test that changing force recalculates acceleration."""
    ball = Ball("10", "10", ("0", "0"), ("10", "5"), ("0", "0"))
    initial_acc = ball.acceleration
    assert initial_acc == (Decimal("1"), Decimal("0.5"))

    # Change force, acceleration should update
    ball.force = ("20", "10")
    new_acc = ball.acceleration
    assert new_acc == (Decimal("2"), Decimal("1"))
    assert new_acc != initial_acc


def test_speed_setter():
    """Test speed setter with valid input."""
    ball = Ball("10", "10", ("1", "2"), ("0", "0"), ("0", "0"))
    ball.speed = ("5", "6")
    assert ball.speed == (Decimal("5"), Decimal("6"))
    assert isinstance(ball.speed[0], Decimal)


def test_position_setter():
    """Test position setter with valid input."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("1", "2"))
    ball.position = ("3", "4")
    assert ball.position == (Decimal("3"), Decimal("4"))
    assert isinstance(ball.position[0], Decimal)


def test_weight_setter_negative():
    """Test that negative weight in setter raises NegativeInput."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("0", "0"))
    with pytest.raises(NegativeInput):
        ball.weight = "-5"


def test_diameter_setter_negative():
    """Test that negative diameter in setter raises NegativeInput."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("0", "0"))
    with pytest.raises(NegativeInput):
        ball.diameter = "-10"


def test_very_small_diameter():
    """Test with very small diameter (1mm = 0.1cm)."""
    ball = Ball("0.1", "1", ("0", "0"), ("0", "0"), ("0", "0"))
    assert ball.diameter == Decimal("0.001")
    assert ball.diameter > Decimal("0")


def test_very_large_diameter():
    """Test with very large diameter."""
    ball = Ball("10000", "1000", ("0", "0"), ("0", "0"), ("0", "0"))
    assert ball.diameter == Decimal("100")
    assert isinstance(ball.diameter, Decimal)


def test_very_small_weight():
    """Test with very small weight."""
    ball = Ball("10", "0.000001", ("0", "0"), ("0", "0"), ("0", "0"))
    assert ball.weight == Decimal("0.000001")
    assert ball.weight > Decimal("0")


def test_very_large_weight():
    """Test with very large weight."""
    ball = Ball("10", "1000000", ("0", "0"), ("0", "0"), ("0", "0"))
    assert ball.weight == Decimal("1000000")
    assert isinstance(ball.weight, Decimal)


def test_very_precise_speed():
    """Test with very precise speed values."""
    ball = Ball("10", "10", ("1.234567890123456789", "9.876543210987654321"),
                ("0", "0"), ("0", "0"))
    assert isinstance(ball.speed[0], Decimal)
    assert isinstance(ball.speed[1], Decimal)
    # Verify precision is maintained
    assert ball.speed[0] == Decimal("1.234567890123456789")
    assert ball.speed[1] == Decimal("9.876543210987654321")


def test_very_precise_force():
    """Test with very precise force values."""
    ball = Ball("10", "10", ("0", "0"),
                ("0.1234567890123456789", "0.9876543210987654321"),
                ("0", "0"))
    assert isinstance(ball.force[0], Decimal)
    assert isinstance(ball.force[1], Decimal)
    # Verify precision is maintained
    assert ball.force[0] == Decimal("0.1234567890123456789")
    assert ball.force[1] == Decimal("0.9876543210987654321")


def test_negative_speed():
    """Test that negative speed values are allowed."""
    ball = Ball("10", "10", ("-5", "-3"), ("0", "0"), ("0", "0"))
    assert ball.speed == (Decimal("-5"), Decimal("-3"))


def test_negative_force():
    """Test that negative force values are allowed."""
    ball = Ball("10", "10", ("0", "0"), ("-10", "-5"), ("0", "0"))
    assert ball.force == (Decimal("-10"), Decimal("-5"))
    # Acceleration should also be negative
    assert ball.acceleration == (Decimal("-1"), Decimal("-0.5"))


def test_negative_position():
    """Test that negative position values are allowed."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("-5", "-3"))
    assert ball.position == (Decimal("-5"), Decimal("-3"))


def test_none_diameter():
    """Test that None diameter raises InputError."""
    with pytest.raises(InputError):
        Ball(None, "10", ("0", "0"), ("0", "0"), ("0", "0"))


def test_none_weight():
    """Test that None weight raises InputError."""
    with pytest.raises(InputError):
        Ball("10", None, ("0", "0"), ("0", "0"), ("0", "0"))


def test_list_instead_of_tuple():
    """Test that list instead of tuple raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "10", ["1", "2"], ("0", "0"), ("0", "0"))


def test_invalid_string_in_tuple():
    """Test that invalid string in tuple raises InputError."""
    with pytest.raises(InputError):
        Ball("10", "10", ("1", "abc"), ("0", "0"), ("0", "0"))


def test_float_input():
    """Test that float input is converted correctly."""
    ball = Ball(10.5, 5.5, ("2.5", "3.5"), ("0", "0"), ("0", "0"))
    assert ball.diameter == Decimal("0.105")
    assert ball.weight == Decimal("5.5")


def test_int_input():
    """Test that int input is converted correctly."""
    ball = Ball(100, 50, ("2", "3"), ("0", "0"), ("0", "0"))
    assert ball.diameter == Decimal("1.0")
    assert ball.weight == Decimal("50")


def test_acceleration_fractional_force():
    """Test acceleration with fractional force."""
    ball = Ball("10", "4", ("0", "0"), ("1", "2"), ("0", "0"))
    assert ball.acceleration == (Decimal("0.25"), Decimal("0.5"))


def test_acceleration_large_force():
    """Test acceleration with large force."""
    ball = Ball("10", "1", ("0", "0"), ("1000", "500"), ("0", "0"))
    assert ball.acceleration == (Decimal("1000"), Decimal("500"))


def test_acceleration_small_force():
    """Test acceleration with very small force."""
    ball = Ball("10", "100", ("0", "0"), ("0.01", "0.02"), ("0", "0"))
    assert ball.acceleration == (Decimal("0.0001"), Decimal("0.0002"))


def test_acceleration_mixed_signs():
    """Test acceleration with mixed positive/negative forces."""
    ball = Ball("10", "10", ("0", "0"), ("10", "-5"), ("0", "0"))
    assert ball.acceleration == (Decimal("1"), Decimal("-0.5"))


def test_color_default():
    """Test default color is red."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("0", "0"))
    assert ball.color == (255, 0, 0)


def test_color_custom():
    """Test custom color assignment."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(0, 255, 0))
    assert ball.color == (0, 255, 0)


def test_color_modification():
    """Test that color can be modified directly."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("0", "0"))
    ball.color = (0, 0, 255)
    assert ball.color == (0, 0, 255)


def test_str_representation():
    """Test string representation of ball."""
    ball = Ball("10", "5", ("2", "3"), ("4", "5"), ("1", "2"))
    str_repr = str(ball)
    assert "Ball" in str_repr
    assert "m" in str_repr
    assert "kg" in str_repr
    assert "m/s" in str_repr
    assert "N" in str_repr


def test_repr_representation():
    """Test developer representation of ball."""
    ball = Ball("10", "5", ("2", "3"), ("4", "5"), ("1", "2"))
    repr_str = repr(ball)
    assert "Ball(" in repr_str
    assert isinstance(eval(repr_str.replace("Ball(", "Ball(")), type(ball))


def test_multiple_property_changes():
    """Test multiple property changes in sequence."""
    ball = Ball("10", "10", ("1", "1"), ("10", "10"), ("0", "0"))
    initial_acc = ball.acceleration

    ball.weight = "20"
    assert ball.acceleration != initial_acc

    ball.force = ("5", "5")
    assert ball.acceleration == (Decimal("0.25"), Decimal("0.25"))

    old_acc = ball.acceleration
    ball.diameter = "20"
    assert ball.acceleration == old_acc

    ball.speed = ("10", "10")
    ball.position = ("5", "5")
    assert ball.speed == (Decimal("10"), Decimal("10"))
    assert ball.position == (Decimal("5"), Decimal("5"))

#  =========================================================================


def test_precision_through_operations():
    """Test that precision is maintained through operations."""
    ball = Ball("10", "10", ("0", "0"), ("0", "0"), ("0", "0"))

    # Set very precise values
    ball.speed = ("1.2345678901234567890123456789", "0")
    ball.force = ("9.8765432109876543210987654321", "0")
    ball.position = ("5.5555555555555555555555555555", "0")

    # Verify all maintain precision
    assert isinstance(ball.speed[0], Decimal)
    assert isinstance(ball.force[0], Decimal)
    assert isinstance(ball.position[0], Decimal)
    assert isinstance(ball.acceleration[0], Decimal)

    # Acceleration should be calculated precisely
    expected_acc = Decimal("9.8765432109876543210987654321") / Decimal("10")
    assert abs(ball.acceleration[0] - expected_acc) < Decimal("1e-30")


def test_edge_case_zero_force_after_change():
    """Test setting force to zero after non-zero force."""
    ball = Ball("10", "10", ("0", "0"), ("10", "10"), ("0", "0"))
    assert ball.acceleration == (Decimal("1"), Decimal("1"))

    ball.force = ("0", "0")
    assert ball.acceleration == (Decimal("0"), Decimal("0"))


def test_edge_case_very_small_weight():
    """Test acceleration with very small weight."""
    ball = Ball("10", "0.0001", ("0", "0"), ("1", "1"), ("0", "0"))
    # a = F/m = 1/0.0001 = 10000
    assert ball.acceleration == (Decimal("10000"), Decimal("10000"))


def test_all_properties_decimal_type():
    """Test that all numeric properties return Decimal."""
    ball = Ball("10", "10", ("1", "2"), ("3", "4"), ("5", "6"))

    assert isinstance(ball.diameter, Decimal)
    assert isinstance(ball.weight, Decimal)
    assert isinstance(ball.speed[0], Decimal)
    assert isinstance(ball.speed[1], Decimal)
    assert isinstance(ball.force[0], Decimal)
    assert isinstance(ball.force[1], Decimal)
    assert isinstance(ball.position[0], Decimal)
    assert isinstance(ball.position[1], Decimal)
    assert isinstance(ball.acceleration[0], Decimal)
    assert isinstance(ball.acceleration[1], Decimal)
