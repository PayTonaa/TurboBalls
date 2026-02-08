"""
Comprehensive integration tests for SimulationGame class.
"""

from decimal import Decimal
import pygame
from board import Board
from simulation import SimulationGame
from object import Ball
from physic_engine import PhysicEngine

pygame.init()
pygame.display.set_mode((1000, 950), pygame.HIDDEN)


def test_initialization():
    """
    Verifies that game initializes UI, physics engine and default values.
    """
    board = Board(ppm=100)
    sim = SimulationGame(board)

    assert sim.run is True
    assert sim.move is False
    assert sim.width == 1000
    assert sim.height == 950
    assert sim.physic_engine is not None
    assert sim.btn_start is not None


def test_handle_global_events_start_stop():
    """
    Tests if Start and Stop buttons correctly toggle the move flag.
    """
    board = Board(ppm=100)
    sim = SimulationGame(board)

    start_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (910, 270), "button": 1}
    )
    stop_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (910, 320), "button": 1}
    )

    sim.handle_global_events(start_event)
    assert sim.move is True

    sim.handle_global_events(stop_event)
    assert sim.move is False


def test_reset_simulation_full_state():
    """
    Tests reset logic: clears balls, resets time, stops movement.
    """
    board = Board(ppm=100)
    board.width = 800
    board.height = 800
    sim = SimulationGame(board, total_time=Decimal('20'))

    sim.remaining_time = Decimal('5')
    sim.move = True

    ball = Ball(
        diameter="10", weight="1",
        speed=("0", "0"), force=("0", "0"),
        position=("2", "2"), color=(255, 0, 0)
    )
    board.add_ball(ball)

    sim.reset_simulation()

    assert sim.remaining_time == Decimal('20')
    assert sim.move is False
    assert len(board.balls) == 0
    assert len(sim.physic_engine.balls) == 0


def test_handle_ppm_update():
    """
    Tests changing PPM via UI input and verifies board update.
    """
    board = Board(ppm=100)
    sim = SimulationGame(board)

    sim.ppm_input.visible = True
    sim.ppm_input.insert_data.text = "200"

    confirm_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (500, 375), "button": 1}
    )

    sim.handle_ppm_events(confirm_event)

    assert board.ppm == 200
    assert sim.move is False


def test_handle_time_config_step():
    """
    Tests updating the time step value via UI.
    """
    board = Board(ppm=100)
    sim = SimulationGame(board)

    sim.time_step_input.visible = True
    sim.time_step_input.insert_data.text = "0.05"

    confirm_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (500, 375), "button": 1}
    )

    sim.handle_time_config_events(confirm_event)

    assert sim.time_step == Decimal("0.05")


def test_handle_time_config_total_update():
    """
    Tests updating the total time value via UI.
    """
    board = Board(ppm=100)
    sim = SimulationGame(board)

    sim.total_time_input.visible = True
    sim.total_time_input.insert_data.text = "50"

    confirm_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (500, 375), "button": 1}
    )

    sim.handle_time_config_events(confirm_event)

    assert sim.total_time == Decimal("50")
    assert sim.remaining_time == Decimal("50")


def test_handle_time_config_negative_protection():
    """
    Tests that negative time inputs are ignored.
    """
    board = Board(ppm=100)
    sim = SimulationGame(board)
    original_total = sim.total_time

    sim.total_time_input.visible = True
    sim.total_time_input.insert_data.text = "-10"

    confirm_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (500, 375), "button": 1}
    )

    sim.handle_time_config_events(confirm_event)

    assert sim.total_time == original_total


def test_ball_management_add_ball():
    """
    Tests adding a ball through the Modal UI interaction.
    """
    board = Board(ppm=100)
    board.width = 1000
    board.height = 1000
    sim = SimulationGame(board)

    sim.modal.visible = True
    sim.modal.inputs["diameter"].text = "20"
    sim.modal.inputs["weight"].text = "5"
    sim.modal.inputs["speed_x"].text = "10"
    sim.modal.inputs["speed_y"].text = "10"
    sim.modal.inputs["force_x"].text = "0"
    sim.modal.inputs["force_y"].text = "0"
    sim.modal.inputs["position_x"].text = "2"
    sim.modal.inputs["position_y"].text = "2"
    sim.modal.inputs["color"].text = "255,0,0"

    insert_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (500, 545), "button": 1}
    )

    sim.handle_ball_management_events(insert_event)

    assert len(board.balls) == 1
    assert len(sim.physic_engine.balls) == 1
    assert board.balls[0].diameter == Decimal('0.2')


def test_ball_management_remove_ball():
    """
    Tests removing a ball through the ObjectInspector UI interaction.
    """
    board = Board(ppm=100)
    board.width = 800
    board.height = 800
    sim = SimulationGame(board)

    ball = Ball(
        diameter="10", weight="1",
        speed=("0", "0"), force=("0", "0"),
        position=("2", "2"), color=(0, 0, 0)
    )
    board.add_ball(ball)
    sim.physic_engine.balls = board.get_balls()

    sim.inspector.visible = True
    sim.inspector.current_idx = 0

    delete_event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (500, 400), "button": 1}
    )

    sim.handle_ball_management_events(delete_event)

    assert len(board.balls) == 0
    assert len(sim.physic_engine.balls) == 0


def test_update_physics_flow():
    """
    Tests the main physics update cycle including time decrement.
    """
    board = Board(ppm=100)
    sim = SimulationGame(
        board,
        time_step=Decimal('1.0'),
        total_time=Decimal('10.0')
    )
    sim.move = True

    sim.update_physics()

    assert sim.remaining_time == Decimal('9.0')


def test_draw_execution():
    """
    Runs the draw method to ensure no rendering exceptions occur.
    """
    board = Board(ppm=100)
    sim = SimulationGame(board)

    sim.draw()


def test_reset_restores_initial_time():
    """
    Verifies that remaining_time returns to total_time after reset.
    """
    board = Board(ppm=100)
    initial_total = Decimal('60.0')
    sim = SimulationGame(board, total_time=initial_total)

    sim.remaining_time = Decimal('10.0')
    sim.move = True

    sim.reset_simulation()

    assert sim.remaining_time == initial_total
    assert sim.remaining_time == sim.total_time
    assert sim.move is False


def test_simulation_run_cycle_and_reset():
    """
    Tests scenario: Add 3 balls, run for 2 seconds, then reset.
    """
    board = Board(ppm=50)
    board.width = 1000
    board.height = 1000

    sim = SimulationGame(
        board,
        time_step=Decimal('0.1'),
        total_time=Decimal('10.0')
    )

    ball_1 = Ball(
        diameter="10", weight="1", speed=("1", "1"),
        force=("0", "0"), position=("1", "1"), color=(255, 0, 0)
    )
    ball_2 = Ball(
        diameter="10", weight="1", speed=("-1", "1"),
        force=("0", "0"), position=("3", "3"), color=(0, 255, 0)
    )
    ball_3 = Ball(
        diameter="10", weight="1", speed=("0", "-1"),
        force=("0", "0"), position=("5", "5"), color=(0, 0, 255)
    )

    board.add_ball(ball_1)
    board.add_ball(ball_2)
    board.add_ball(ball_3)

    sim.physic_engine.balls = board.get_balls()

    assert len(board.balls) == 3

    sim.move = True

    for _ in range(20):
        sim.update_physics()

    assert sim.remaining_time == Decimal('8.0')

    sim.reset_simulation()

    assert sim.remaining_time == Decimal('10.0')
    assert len(board.balls) == 0
    assert len(sim.physic_engine.balls) == 0
    assert sim.move is False


def test_linear_movement():
    """
    Verifies that a ball moves according to its velocity vector.
    """
    ball = Ball(
        diameter="10", weight="1",
        speed=("10", "0"), force=("0", "0"),
        position=("0", "0"), color=(255, 255, 255)
    )

    engine = PhysicEngine([ball], ppm=1)
    time_step = Decimal('1.0')

    engine.move_balls(time_step)

    assert ball.position[0] == Decimal('10')
    assert ball.position[1] == Decimal('0')


def test_force_acceleration():
    """
    Verifies that applying force changes velocity (Newton's 2nd Law).
    """
    ball = Ball(
        diameter="10", weight="2",
        speed=("0", "0"), force=("10", "0"),
        position=("0", "0"), color=(255, 255, 255)
    )

    engine = PhysicEngine([ball], ppm=1)
    time_step = Decimal('1.0')

    engine.move_balls(time_step)

    assert ball.speed[0] == Decimal('5')


def test_head_on_collision_rebound():
    """
    Verifies that two balls colliding head-on bounce back (velocity flip).
    """
    b1 = Ball(
        diameter="10", weight="1",
        speed=("5", "0"), force=("0", "0"),
        position=("0", "0"), color=(255, 0, 0)
    )

    b2 = Ball(
        diameter="10", weight="1",
        speed=("-5", "0"), force=("0", "0"),
        position=("9.0", "0"), color=(0, 255, 0)
    )

    engine = PhysicEngine([b1, b2], ppm=1)
    time_step = Decimal('0.1')

    for _ in range(10):
        engine.move_balls(time_step)

    assert b1.speed[0] < Decimal('0')

    assert b2.speed[0] > Decimal('0')
    assert b2.speed[0] > Decimal('0')


def test_ppm_scaling_impact():
    """
    Verifies that changing PPM affects the distance covered in pixels.
    Real world distance (meters) should remain constant, but pixel
    coordinates change.
    """
    ball1 = Ball(
        diameter="2", weight="1",
        speed=("1", "0"), force=("0", "0"),
        position=("0", "0"), color=(0, 0, 0)
    )
    engine1 = PhysicEngine([ball1], ppm=1)
    engine1.move_balls(Decimal('1.0'))
    pos_ppm_1 = ball1.position[0]

    ball2 = Ball(
        diameter="2", weight="1",
        speed=("1", "0"), force=("0", "0"),
        position=("0", "0"), color=(0, 0, 0)
    )
    engine2 = PhysicEngine([ball2], ppm=100)
    engine2.move_balls(Decimal('1.0'))
    pos_ppm_100 = ball2.position[0]
    assert pos_ppm_1 == pos_ppm_100
