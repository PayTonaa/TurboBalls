"""
Ball object class representing a physical ball in the simulation.

This module defines the Ball class with all physical properties:
diameter, weight, speed, force, position, and acceleration.
All calculations use Decimal for high precision.
"""

import decimal
from decimal import Decimal


class NegativeInput(Exception):
    """
    Exception raised when diameter or weight is zero or negative.

    Attributes:
        value: The invalid value that caused the exception.
    """

    def __init__(self, value):
        """
        Initialize exception with invalid value.

        Args:
            value: The value that caused the exception.
        """
        super().__init__("Diameter and weight cannot be 0 and below.")
        self.value = value


class InputError(Exception):
    """
    Exception raised when input cannot be converted to a number.

    Attributes:
        value: The invalid input that caused the exception.
    """

    def __init__(self, value):
        """
        Initialize exception with invalid input.

        Args:
            value: The input that caused the exception.
        """
        super().__init__("All inputs must be a number not a str!")
        self.value = value


class Ball:
    """
    Ball class representing a physical ball in the simulation.

    A ball has physical properties: diameter, weight, speed, force, position.
    Acceleration is automatically calculated from force and weight.
    All values are stored as Decimal for precision.

    Attributes:
        diameter (Decimal): Ball diameter in meters (converted from cm).
        weight (Decimal): Ball weight in kilograms.
        speed (tuple[Decimal, Decimal]): Velocity components (vx, vy) in m/s.
        force (tuple[Decimal, Decimal]): Force components (fx, fy) in Newtons.
        position (tuple[Decimal, Decimal]): Position (x, y) in meters.
        acceleration (tuple[Decimal, Decimal]): Acceleration (ax, ay) in m/s².
        color (tuple[int, int, int]): RGB color values for display.

    Example:
        >>> ball = Ball("100", "10", ("5", "3"), ("0", "-9.81"), ("0", "0"))
        >>> # Creates ball with:
        >>> # - diameter: 100cm = 1.0m
        >>> # - weight: 10kg
        >>> # - speed: (5, 3) m/s
        >>> # - force: (0, -9.81) N (gravity)
        >>> # - position: (0, 0) m
    """

    def __init__(self, diameter, weight, speed=('0', '0'),
                 force=('0', '0'), position=('0', '0'),
                 color=(255, 0, 0)):
        """
        Initialize a new Ball instance.

        Args:
            diameter (int|str): Diameter in centimeters (converted to meters).
            weight (int|str): Weight in kilograms. Must be positive.
            speed (tuple[str, str]): Initial velocity (vx, vy) in m/s.
                                     Default: ('0', '0').
            force (tuple[str, str]): Constant force (fx, fy) in Newtons.
                                      Default: ('0', '0').
            position (tuple[str, str]): Initial position (x, y) in meters.
                                        Default: ('0', '0').
            color (tuple[int, int, int]): RGB color for display.
                                          Default: (255, 0, 0) = red.

        Raises:
            NegativeInput: If diameter or weight is zero or negative.
            InputError: If any input cannot be converted to Decimal.
        """

        decimal.getcontext().prec = 20

        # !!!Convert diameter from cm to meters!!!
        diameter_cm = self.checker_diameter_weight(diameter)
        self._diameter = diameter_cm / Decimal('100')

        self._weight = self.checker_diameter_weight(weight)

        self._speed = self.conversion_sfp(speed)
        self._force = self.conversion_sfp(force)
        self._position = self.conversion_sfp(position)

        self.color = color

        self._acceleration = self.calc_acceleration()

    @property
    def diameter(self):
        """
        Get ball diameter in meters.

        Returns:
            Decimal: Diameter in meters.
        """
        return self._diameter

    @diameter.setter
    def diameter(self, new_diameter):
        """
        Set diameter (expects value in centimeters, converts to meters).

        Args:
            new_diameter (int|str): New diameter in centimeters.

        Raises:
            NegativeInput: If diameter is zero or negative.
            InputError: If value cannot be converted to Decimal.
        """
        diameter_cm = self.checker_diameter_weight(new_diameter)
        self._diameter = diameter_cm / Decimal('100')

    @property
    def weight(self):
        """
        Get ball weight in kilograms.

        Returns:
            Decimal: Weight in kilograms.
        """
        return self._weight

    @weight.setter
    def weight(self, new_weight):
        """
        Set weight and recalculate acceleration.

        Args:
            new_weight (int|str): New weight in kilograms. Must be positive.

        Raises:
            NegativeInput: If weight is zero or negative.
            InputError: If value cannot be converted to Decimal.
        """
        self._weight = self.checker_diameter_weight(new_weight)
        # F = ma !!!
        self._acceleration = self.calc_acceleration()

    @property
    def speed(self):
        """
        Get speed as tuple of (vx, vy) in m/s.

        Returns:
            tuple[Decimal, Decimal]: Velocity components (vx, vy).
        """
        return self._speed

    @speed.setter
    def speed(self, new_speed):
        """
        Set speed, validating and converting to Decimal tuple.

        Args:
            new_speed (tuple[str, str]): New velocity (vx, vy) in m/s.

        Raises:
            InputError: If value cannot be converted to Decimal tuple.
        """
        self._speed = self.conversion_sfp(new_speed)

    @property
    def force(self):
        """
        Get force as tuple of (fx, fy) in Newtons.

        Returns:
            tuple[Decimal, Decimal]: Force components (fx, fy).
        """
        return self._force

    @force.setter
    def force(self, new_force):
        """
        Set force and recalculate acceleration.

        Args:
            new_force (tuple[str, str]): New force (fx, fy) in Newtons.

        Raises:
            InputError: If value cannot be converted to Decimal tuple.
        """
        self._force = self.conversion_sfp(new_force)
        # F = ma !!!
        self._acceleration = self.calc_acceleration()

    @property
    def position(self):
        """
        Get position as tuple of (x, y) in meters.

        Returns:
            tuple[Decimal, Decimal]: Position coordinates (x, y).
        """
        return self._position

    @position.setter
    def position(self, new_position):
        """
        Set position, validating and converting to Decimal tuple.

        Args:
            new_position (tuple[str, str]): New position (x, y) in meters.

        Raises:
            InputError: If value cannot be converted to Decimal tuple.
        """
        self._position = self.conversion_sfp(new_position)

    @property
    def acceleration(self):
        """
        Get acceleration as tuple of (ax, ay) in m/s².

        Acceleration is calculated from force and weight: a = F / m

        Returns:
            tuple[Decimal, Decimal]: Acceleration components (ax, ay).
        """
        return self._acceleration

    def calc_acceleration(self):
        """
        Calculate acceleration from force and weight.

        Formula: a = F / m
        If weight is 0, returns (0, 0) to avoid division by zero.

        Returns:
            tuple[Decimal, Decimal]: Acceleration (ax, ay) in m/s².
        """
        fx, fy = self._force
        # weigh check to be safe
        if self._weight == Decimal('0'):
            return (Decimal('0'), Decimal('0'))
        ax = fx / self._weight
        ay = fy / self._weight
        return (ax, ay)

    def checker_diameter_weight(self, value):
        """
        Validate and convert diameter or weight value.

        Args:
            value (int|str): Value to validate and convert.

        Returns:
            Decimal: Converted and validated value.

        Raises:
            NegativeInput: If value is zero or negative.
            InputError: If value cannot be converted to Decimal.
        """
        value = self.conversion(value)
        if value <= Decimal('0'):
            raise NegativeInput(value)
        return value

    def conversion(self, data):
        """
        Convert input to Decimal.

        Args:
            data (int|str|float): Value to convert.

        Returns:
            Decimal: Converted value.

        Raises:
            InputError: If conversion fails.
        """
        try:
            data = Decimal(data)
        except (decimal.InvalidOperation, TypeError, ValueError):
            raise InputError(data)
        return data

    def conversion_sfp(self, value):
        """
        Convert speed, position, or force from tuple of strings
        to tuple of Decimal values.

        Args:
            value (tuple[str, str]): Tuple of two string values to convert.

        Returns:
            tuple[Decimal, Decimal]: Tuple of two Decimal values.

        Raises:
            InputError: If conversion fails or tuple is invalid.
        """
        if isinstance(value, list):
            raise InputError(value)
        if not value or len(value) != 2:
            raise InputError(value)
        try:
            value_decimal = tuple(Decimal(x) for x in value)
        except (decimal.InvalidOperation, TypeError, ValueError):
            raise InputError(value)
        return value_decimal

    def __str__(self):
        """
        String representation of the ball for user display.

        Returns:
            str: Human-readable description of ball properties.
        """
        return (f"Ball: diameter={self._diameter}m, "
                f"weight={self._weight}kg, "
                f"speed={self._speed}m/s, "
                f"force={self._force}N, "
                f"position={self._position}m")

    def __repr__(self):
        """
        Developer-friendly representation of the ball.

        Returns:
            str: Detailed representation suitable for debugging.
        """
        return (f"Ball(diameter={self._diameter!r}, "
                f"weight={self._weight!r}, "
                f"speed={self._speed!r}, "
                f"force={self._force!r}, "
                f"position={self._position!r}, "
                f"color={self.color!r})")
