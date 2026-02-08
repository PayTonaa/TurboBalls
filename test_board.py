from board import Board, DimensionError, PpxError
from object import Ball
from decimal import Decimal
import pytest


def test_board_initialization():
    """Test board initializes with correct default values."""
    board = Board()
    assert board.width == 800
    assert board.height == 800
    assert board.ppm == 50
    assert board.balls == []
    assert board.surface is not None
    assert board.rect is not None


def test_board_initialization_custom_ppm():
    """Test board initializes with custom ppm value."""
    board = Board(ppm=100)
    assert board.ppm == 100
    assert board.width == 800
    assert board.height == 800


def test_board_invalid_ppm():
    """Test board raises PpxError for invalid ppm values."""
    with pytest.raises(PpxError):
        Board(ppm=-10)
    with pytest.raises(PpxError):
        Board(ppm=0)
    with pytest.raises(PpxError):
        Board(ppm="invalid")
    with pytest.raises(PpxError):
        Board(ppm=3.14)


def test_add_board_normal():
    """Test adding multiple balls normally."""
    board = Board(ppm=40)
    ball1 = Ball("100", "15", ("2", "3"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    board.add_ball(ball1)

    ball2 = Ball("100", "10", ("-3", "-2"), ("0", "0"), ("2", "-7"),
                 color=(0, 255, 0))
    board.add_ball(ball2)

    ball3 = Ball("20", "5", ("4", "-2"), ("0", "0"), ("1", "4.34238732483"),
                 color=(0, 0, 255))
    board.add_ball(ball3)

    assert len(board.get_balls()) == 3
    assert ball1 in board.get_balls()
    assert ball2 in board.get_balls()
    assert ball3 in board.get_balls()


def test_add_ball_nearly_overlapping_balls():
    """Test adding balls that are close but not overlapping."""
    board = Board(ppm=50)
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    board.add_ball(ball1)
    ball2 = Ball("100", "8", ("5", "5"), ("0", "0"), ("0.8946546", "-0.4573"),
                 color=(0, 255, 0))
    board.add_ball(ball2)
    assert ball1 in board.get_balls()
    assert ball2 in board.get_balls()
    assert len(board.get_balls()) == 2


def test_add_ball_overlapping_balls():
    """Test that overlapping balls raise DimensionError."""
    board = Board(ppm=50)
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    board.add_ball(ball1)
    ball2 = Ball("100", "8", ("5", "5"), ("0", "0"), ("0.8890046", "-0.4573"),
                 color=(0, 255, 0))
    with pytest.raises(DimensionError):
        board.add_ball(ball2)


def test_add_ball_touching_balls():
    """Test that add_ball raises DimensionError when balls are touching."""
    board = Board(ppm=50)
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    board.add_ball(ball1)

    # Ball touching ball1 (distance == sum of radii)
    # Position (10, 0) means they touch because radii are 5 + 5
    ball2 = Ball("100", "10", ("0", "0"), ("0", "0"), ("10", "0"),
                 color=(0, 255, 0))
    with pytest.raises(DimensionError):
        board.add_ball(ball2)


def test_add_ball_inside_another_ball():
    """Test that add_ball raises DimensionError when ball is inside another."""
    board = Board(ppm=50)
    ball1 = Ball("100", "20", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    board.add_ball(ball1)

    # Small ball inside ball1
    ball2 = Ball("100", "3", ("2", "2"), ("0", "0"), ("1", "0"),
                 color=(0, 255, 0))
    with pytest.raises(DimensionError):
        board.add_ball(ball2)


def test_add_ball_exceeds_board_width():
    """Test that add_ball raises DimensionError when ball exceeds width."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("8.5", "0"),
                color=(255, 255, 255))
    with pytest.raises(DimensionError):
        board.add_ball(ball)


def test_add_ball_exceeds_board_height():
    """Test that add_ball raises DimensionError when ball exceeds height."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "8.5"),
                color=(255, 255, 255))
    with pytest.raises(DimensionError):
        board.add_ball(ball)


def test_add_ball_at_board_edge():
    """Test that add_ball allows balls at board edge limits."""
    board = Board(ppm=50)
    # Max position with radius 0.5m: 8.0 - 0.5 = 7.5m
    ball = Ball("100", "5", ("7.5", "7.5"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()


def test_add_multiple_overlapping_detection():
    """Test overlap detection with multiple balls on board."""
    board = Board(ppm=50)
    ball1 = Ball("100", "6", ("-3", "-3"), ("0", "0"), ("0.6", "0"),
                 color=(255, 255, 255))
    ball2 = Ball("100", "6", ("3", "3"), ("0", "0"), ("-0.6", "0"),
                 color=(0, 255, 0))
    board.add_ball(ball1)
    board.add_ball(ball2)

    ball3 = Ball("100", "6", ("-2", "-2"), ("0", "0"), ("0", "0"),
                 color=(0, 0, 255))
    with pytest.raises(DimensionError):
        board.add_ball(ball3)


def test_add_ball_with_string_parameters():
    """Verify explicitly that string parameters are handled."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert len(board.get_balls()) == 1


def test_add_ball_none():
    """Test that adding None raises TypeError."""
    board = Board(ppm=50)
    with pytest.raises(TypeError):
        board.add_ball(None)


def test_remove_ball():
    """Test removing a ball from the board."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert len(board.get_balls()) == 1

    board.remove_ball(ball)
    assert len(board.get_balls()) == 0
    assert ball not in board.get_balls()


def test_remove_ball_not_in_board():
    """Test that removing non-existent ball raises ValueError."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    with pytest.raises(ValueError):
        board.remove_ball(ball)


def test_get_balls():
    """Test getting list of balls."""
    board = Board(ppm=50)
    assert board.get_balls() == []
    assert isinstance(board.get_balls(), list)

    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    ball2 = Ball("100", "10", ("0", "0"), ("0", "0"), ("2", "0"),
                 color=(0, 255, 0))
    board.add_ball(ball1)
    board.add_ball(ball2)

    balls = board.get_balls()
    assert len(balls) == 2
    assert ball1 in balls
    assert ball2 in balls


def test_calculate_center():
    """Test center calculation."""
    board = Board(ppm=50)
    cx, cy = board.calculate_center()
    assert cx == 400
    assert cy == 400
    assert isinstance(cx, int)
    assert isinstance(cy, int)


# ============================================================================
# HARDCORE EDGE CASE TESTS
# ============================================================================

def test_ball_at_exact_boundary():
    """Test ball positioned exactly at boundary (including radius)."""
    board = Board(ppm=50)
    # Max position: 8.0 - 0.5 = 7.5m (exactly at edge)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("7.5", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()


def test_ball_just_outside_boundary():
    """Test ball positioned just outside boundary."""
    board = Board(ppm=50)
    # Position 7.5 + 0.5 + epsilon = 8.0 + epsilon (outside)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("8.01", "0"),
                color=(255, 255, 255))
    with pytest.raises(DimensionError):
        board.add_ball(ball)


def test_very_small_ball_at_edge():
    """Test very small ball at board edge."""
    board = Board(ppm=50)
    # Very small ball (1mm = 0.1cm = 0.001m radius)
    # Can be very close to edge
    ball = Ball("0.1", "1", ("0", "0"), ("0", "0"), ("7.999", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()


def test_very_large_ball_centered():
    """Test very large ball that just fits when centered."""
    board = Board(ppm=50)
    # Large ball with diameter 15.9m (radius 7.95m)
    # Should fit exactly: 7.95 <= 8.0
    ball = Ball("1590", "100", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()


def test_very_large_ball_too_big():
    """Test very large ball that doesn't fit."""
    board = Board(ppm=50)
    # Ball with diameter 16.1m (radius 8.05m) - too big
    ball = Ball("1610", "100", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    with pytest.raises(DimensionError):
        board.add_ball(ball)


def test_multiple_balls_corner_positions():
    """Test multiple balls in corner positions."""
    board = Board(ppm=50)
    # Add balls in all four corners
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("7.5", "7.5"),
                 color=(255, 0, 0))
    ball2 = Ball("100", "10", ("0", "0"), ("0", "0"), ("-7.5", "7.5"),
                 color=(0, 255, 0))
    ball3 = Ball("100", "10", ("0", "0"), ("0", "0"), ("7.5", "-7.5"),
                 color=(0, 0, 255))
    ball4 = Ball("100", "10", ("0", "0"), ("0", "0"), ("-7.5", "-7.5"),
                 color=(255, 255, 0))

    board.add_ball(ball1)
    board.add_ball(ball2)
    board.add_ball(ball3)
    board.add_ball(ball4)

    assert len(board.get_balls()) == 4


def test_balls_different_sizes_overlap():
    """Test overlap detection with balls of different sizes."""
    board = Board(ppm=50)
    # Large ball
    ball1 = Ball("200", "20", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    board.add_ball(ball1)

    # Small ball that overlaps with large ball
    # Distance from center: 0.8m, but radius sum is 0.1 + 0.1 = 0.2m
    # Actually, ball1 radius is 1.0m, so small ball at 0.8m overlaps
    ball2 = Ball("20", "1", ("0", "0"), ("0", "0"), ("0.8", "0"),
                 color=(0, 255, 0))
    with pytest.raises(DimensionError):
        board.add_ball(ball2)


def test_balls_different_sizes_no_overlap():
    """Test no overlap with balls of different sizes."""
    board = Board(ppm=50)
    # Large ball
    ball1 = Ball("200", "20", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    board.add_ball(ball1)

    # Small ball that doesn't overlap
    # Distance: 1.2m, radius sum: 1.0 + 0.1 = 1.1m, so 1.2 > 1.1 (no overlap)
    ball2 = Ball("20", "1", ("0", "0"), ("0", "0"), ("1.2", "0"),
                 color=(0, 255, 0))
    board.add_ball(ball2)
    assert len(board.get_balls()) == 2


def test_negative_position_boundary():
    """Test ball at negative boundary position."""
    board = Board(ppm=50)
    # Negative edge: -7.5m
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("-7.5", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()


def test_negative_position_outside():
    """Test ball outside negative boundary."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("-8.1", "0"),
                color=(255, 255, 255))
    with pytest.raises(DimensionError):
        board.add_ball(ball)


def test_precise_position_calculation():
    """Test precise position calculations with Decimal."""
    board = Board(ppm=50)
    # Use very precise position
    ball = Ball("100", "10", ("0", "0"), ("0", "0"),
                ("7.499999999999999", "0"), color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()


def test_different_ppm_boundaries():
    """Test boundary calculations with different ppm values."""
    # With ppm=100, boundaries are 800/(2*100) = 4.0m
    board = Board(ppm=100)
    # Ball at edge: 4.0 - 0.5 = 3.5m
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("3.5", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()

    # Ball outside: 3.6m > 3.5m (with radius)
    ball2 = Ball("100", "10", ("0", "0"), ("0", "0"), ("3.6", "0"),
                 color=(0, 255, 0))
    with pytest.raises(DimensionError):
        board.add_ball(ball2)


def test_remove_and_readd_ball():
    """Test removing and re-adding the same ball."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert len(board.get_balls()) == 1

    board.remove_ball(ball)
    assert len(board.get_balls()) == 0

    # Can add it back
    board.add_ball(ball)
    assert len(board.get_balls()) == 1
    assert ball in board.get_balls()


def test_multiple_balls_remove_one():
    """Test removing one ball from multiple balls."""
    board = Board(ppm=50)
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 0, 0))
    ball2 = Ball("100", "10", ("0", "0"), ("0", "0"), ("2", "0"),
                 color=(0, 255, 0))
    ball3 = Ball("100", "10", ("0", "0"), ("0", "0"), ("-2", "0"),
                 color=(0, 0, 255))

    board.add_ball(ball1)
    board.add_ball(ball2)
    board.add_ball(ball3)

    assert len(board.get_balls()) == 3

    board.remove_ball(ball2)
    assert len(board.get_balls()) == 2
    assert ball1 in board.get_balls()
    assert ball2 not in board.get_balls()
    assert ball3 in board.get_balls()


def test_overlap_after_removal():
    """Test that balls can overlap after one is removed."""
    board = Board(ppm=50)
    # Two balls that would overlap
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 255, 255))
    ball2 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0.8", "0"),
                 color=(0, 255, 0))

    board.add_ball(ball1)
    # This should fail due to overlap
    with pytest.raises(DimensionError):
        board.add_ball(ball2)

    # Remove ball1, now ball2 can be added
    board.remove_ball(ball1)
    board.add_ball(ball2)
    assert ball2 in board.get_balls()


def test_ball_at_origin():
    """Test ball positioned exactly at origin (0, 0)."""
    board = Board(ppm=50)
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    board.add_ball(ball)
    assert ball in board.get_balls()


def test_balls_forming_circle():
    """Test multiple balls arranged in a circle pattern."""
    board = Board(ppm=50)
    import math

    # Arrange 6 small balls in a circle around origin
    radius = Decimal('2')  # Circle radius
    num_balls = 6
    ball_diameter = "50"  # 0.5m diameter

    for i in range(num_balls):
        angle = 2 * math.pi * i / num_balls
        x = radius * Decimal(str(math.cos(angle)))
        y = radius * Decimal(str(math.sin(angle)))
        ball = Ball(ball_diameter, "10", ("0", "0"), ("0", "0"),
                    (str(x), str(y)), color=(255, 0, 0))
        board.add_ball(ball)

    assert len(board.get_balls()) == num_balls


def test_extreme_ppm_values():
    """Test board with extreme ppm values."""
    # Very small ppm
    board1 = Board(ppm=1)
    assert board1.ppm == 1
    # Boundaries: 800/(2*1) = 400m
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("399.5", "0"),
                 color=(255, 255, 255))
    board1.add_ball(ball1)

    # Very large ppm
    board2 = Board(ppm=1000)
    assert board2.ppm == 1000
    # Boundaries: 800/(2*1000) = 0.4m
    ball2 = Ball("10", "1", ("0", "0"), ("0", "0"), ("0.35", "0"),
                 color=(255, 255, 255))
    board2.add_ball(ball2)


def test_get_balls_returns_reference():
    """Test that get_balls returns reference to actual list."""
    board = Board(ppm=50)
    balls_list = board.get_balls()
    assert balls_list == []

    # Modifying returned list should modify board's list
    ball = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                color=(255, 255, 255))
    balls_list.append(ball)
    assert len(board.get_balls()) == 1
    assert ball in board.get_balls()


def test_remove_balls():
    """Test removing balls from the board."""
    board = Board(ppm=50)
    ball1 = Ball("100", "10", ("0", "0"), ("0", "0"), ("0", "0"),
                 color=(255, 0, 0))
    ball2 = Ball("100", "10", ("0", "0"), ("0", "0"), ("2", "0"),
                 color=(0, 255, 0))

    board.add_ball(ball1)
    board.add_ball(ball2)

    assert len(board.get_balls()) == 2

    board.remove_all_balls()
    assert len(board.get_balls()) == 0
    assert ball1 not in board.get_balls()
    assert ball2 not in board.get_balls()
