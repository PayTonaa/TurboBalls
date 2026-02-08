"""
Board class representing the simulation area for balls.

This module defines the Board class which manages the visual representation
and boundaries of the simulation area. It handles ball placement validation,
coordinate conversion between physical (meters) and screen (pixels), and
rendering of balls on the board.
"""

import pygame
from decimal import Decimal


class DimensionError(Exception):
    """
    Exception raised when ball position is outside board boundaries.

    Attributes:
        ball: The ball object that caused the exception.
    """

    def __init__(self, ball):
        """
        Initialize exception with invalid ball.

        Args:
            ball (Ball): The ball that caused the exception.
        """
        super().__init__("Wrong Ball coordinates")
        self.ball = ball


class PpxError(Exception):
    """
    Exception raised when pixels per meter (ppm) is invalid.

    Attributes:
        value: The invalid value that caused the exception.
    """

    def __init__(self, value):
        """
        Initialize exception with invalid value.

        Args:
            value: The value that caused the exception.
        """
        super().__init__("Pixels per meter (ppm) must be a positive integer.")
        self.value = value


class Board:
    """
    Board class representing the simulation area for balls.

    The board has a fixed size (800x800 pixels) and uses a coordinate system
    where (0,0) is at the center. The board uses pixels per meter (ppm) to
    convert between physical coordinates (meters) and screen coordinates.

    Attributes:
        width (int): Board width in pixels (hardcoded: 800).
        height (int): Board height in pixels (hardcoded: 800).
        ppm (int): Pixels per meter conversion factor.
        balls (list[Ball]): List of Ball objects on the board.
        surface (pygame.Surface): Pygame surface for drawing the board.
        rect (pygame.Rect): Rectangle defining board position on screen.
        clean_background (pygame.Surface): Copy of background for redrawing.

    IMPORTANT: the board will be fully customizable in the future!!!

    Example:
        >>> board = Board(ppm=50)
        >>> # Creates 800x800 pixel board
        >>> # Physical boundaries: ±8.0 meters (800/(2*50))
    """

    def __init__(self, ppm=50):
        """
        Initialize the board with specified pixels per meter.

        Args:
            ppm (int): Pixels per meter conversion factor. Must be positive.

        Raises:
            PpxError: If ppm is not a positive integer.
        """
        from decimal import getcontext
        getcontext().prec = 50

        # Change in future !!!
        self.width = 800
        self.height = 800

        # Calculate center position for screen placement
        position = ((self.width + 60) // 2, (self.height + 150) // 2)

        self.checker_ppm(ppm)
        self.ppm = ppm
        self.balls = []

        self.surface = pygame.Surface((self.width, self.height))
        self.rect = self.surface.get_rect(center=position)

        self._create_background()
        self.clean_background = self.surface.copy()

    def checker_ppm(self, value):
        """
        Validate that pixels per meter is a positive integer.

        Args:
            value: Value to validate.

        Returns:
            int: The validated value (same as input if valid).

        Raises:
            PpxError: If value is not a positive integer.
        """
        if not isinstance(value, int) or value <= 0:
            raise PpxError(value)
        return value

    def _create_background(self):
        """
        Create the board background with grid lines and axes.

        Draws a brown background with a grid pattern based on ppm,
        black axes at the center (0,0), and a dark brown border.
        Grid lines are spaced according to ppm (1 meter = ppm pixels).
        """
        # Colors
        SADDLE_BROWN = (139, 69, 19)  # Main background color
        GRID_COLOR = (120, 60, 10)    # Darker brown for grid lines
        AXIS_COLOR = (0, 0, 0)        # Black for main axes (0,0)
        BORDER_COLOR = (80, 40, 5)    # Dark brown for border

        self.surface.fill(SADDLE_BROWN)
        cx, cy = self.calculate_center()

        # Draw vertical grid lines
        for x in range(0, self.width // 2, self.ppm):
            pygame.draw.line(self.surface, GRID_COLOR,
                             (cx + x, 0), (cx + x, self.height), 1)
            pygame.draw.line(self.surface, GRID_COLOR,
                             (cx - x, 0), (cx - x, self.height), 1)

        # Draw horizontal grid lines
        for y in range(0, self.height // 2, self.ppm):
            pygame.draw.line(self.surface, GRID_COLOR,
                             (0, cy + y), (self.width, cy + y), 1)
            pygame.draw.line(self.surface, GRID_COLOR,
                             (0, cy - y), (self.width, cy - y), 1)

        # Draw main axes thicker
        pygame.draw.line(self.surface, AXIS_COLOR,
                         (cx, 0), (cx, self.height), 3)
        pygame.draw.line(self.surface, AXIS_COLOR,
                         (0, cy), (self.width, cy), 3)

        pygame.draw.rect(self.surface, BORDER_COLOR,
                         (0, 0, self.width, self.height), 6)

    def draw(self, screen):
        """
        Draw the board surface onto the given screen.

        Args:
            screen (pygame.Surface): The screen surface to draw on.
        """
        screen.blit(self.surface, self.rect)

    def calculate_center(self):
        """
        Calculate the center point of the board in pixels.

        Returns:
            tuple[int, int]: (center_x, center_y) coordinates in pixels.
        """
        center_x = self.width // 2
        center_y = self.height // 2
        return (center_x, center_y)

    def add_ball(self, ball):
        """
        Add a ball to the board after validating its position.

        Validates that:
        1. The ball fits within board boundaries (including radius)
        2. The ball doesn't overlap with existing balls

        Args:
            ball (Ball): The ball object to add.

        Raises:
            DimensionError: If ball is outside boundaries or overlaps.
            TypeError: If ball is None or not a Ball instance.
        """
        if ball is None:
            raise TypeError("Ball cannot be None")

        pos_x, pos_y = ball.position
        radius = ball.diameter / Decimal('2')

        # Check if ball fits
        max_x = (Decimal(self.width) /
                 (Decimal('2') * Decimal(self.ppm)))
        max_y = (Decimal(self.height) /
                 (Decimal('2') * Decimal(self.ppm)))

        if abs(pos_x) + radius > max_x:
            raise DimensionError(ball)
        if abs(pos_y) + radius > max_y:
            raise DimensionError(ball)

        # Check for overlaps with existing balls
        for existing_ball in self.balls:
            existing_x, existing_y = existing_ball.position
            dx = existing_x - pos_x
            dy = existing_y - pos_y
            distance_sq = dx**2 + dy**2

            existing_radius = existing_ball.diameter / Decimal('2')
            min_distance_sq = (radius + existing_radius)**2

            if distance_sq <= min_distance_sq:
                raise DimensionError(ball)

        self.balls.append(ball)

    def remove_ball(self, ball):
        """
        Remove a ball from the board.

        Args:
            ball (Ball): The ball object to remove.

        Raises:
            ValueError: If ball is not in the board's ball list.
        """
        if ball not in self.balls:
            raise ValueError("Ball not found on board")
        self.balls.remove(ball)

    def remove_all_balls(self):
        """
        Remove all balls from the board.

        Clears the entire ball list. Used for resetting simulation.
        """
        self.balls.clear()

    def get_balls(self):
        """
        Get the list of all balls on the board.

        Returns:
            list[Ball]: List of Ball objects currently on the board.
                       Returns reference to actual list (not a copy).
        """
        return self.balls

    def display_balls(self):
        """
        Draw all balls on the board surface.

        Converts ball positions from physical coordinates (meters)
        to screen coordinates (pixels) and draws them as circles.
        The coordinate system has (0,0) at the center, with y-axis
        inverted (positive y goes up in physics, down on screen).
        """
        cx, cy = self.calculate_center()

        # removes old ball drawings
        self.surface.blit(self.clean_background, (0, 0))

        # Draw each ball
        for ball in self.balls:
            # pygame doesnt support decimal type so float
            pos_x_pixels = cx + float(ball.position[0] * Decimal(self.ppm))
            pos_y_pixels = cy - float(ball.position[1] * Decimal(self.ppm))
            position_on_board = (pos_x_pixels, pos_y_pixels)
            radius_pixels = float(
                (ball.diameter / Decimal('2')) * Decimal(self.ppm))

            pygame.draw.circle(self.surface, ball.color, position_on_board,
                               int(radius_pixels))

    def update_ppm(self, new_ppm):
        """
        Update PPM and redraw background grid.

        When PPM changes, the physical boundaries change, so the grid
        must be redrawn to match the new scale.

        Args:
            new_ppm (int): New pixels per meter value. Must be positive.

        Raises:
            PpxError: If new_ppm is not a positive integer.
        """
        self.ppm = self.checker_ppm(new_ppm)
        self._create_background()
        self.clean_background = self.surface.copy()

    def __str__(self):
        """
        String representation of the board.

        Returns:
            str: Human-readable description of board state.
        """
        return (f"Board: {len(self.balls)} balls, "
                f"ppm={self.ppm}, "
                f"size={self.width}x{self.height}px")

    def __repr__(self):
        """
        Developer-friendly representation of the board.

        Returns:
            str: Detailed representation suitable for debugging.
        """
        return (f"Board(ppm={self.ppm!r}, "
                f"balls={len(self.balls)}, "
                f"width={self.width}, "
                f"height={self.height})")
