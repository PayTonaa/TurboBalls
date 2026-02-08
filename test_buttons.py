import pygame
from decimal import Decimal
from buttons import Button, BallModal, SingleInput, ObjectInspector

pygame.init()
pygame.display.set_mode((1, 1), pygame.HIDDEN)


def test_button_click_scenarios():
    """
    Tests Button interactions: click inside, click outside, and right-click.
    """
    btn = Button("Test", 100, 100, 50, 50, (0, 0, 0), (0, 0, 0), None, 20)

    click_inside = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                      {"pos": (125, 125), "button": 1})
    click_outside = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                       {"pos": (0, 0), "button": 1})
    right_click = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                     {"pos": (125, 125), "button": 3})

    assert btn.is_clicked(click_inside) is True
    assert btn.is_clicked(click_outside) is False
    assert btn.is_clicked(right_click) is False


def test_modal_data_extraction():
    """
    Tests if BallModal correctly converts valid text input
    into data dictionary.
    """
    modal = BallModal(None)

    modal.inputs["diameter"].text = "50"
    modal.inputs["weight"].text = "10"
    modal.inputs["speed_x"].text = "5"
    modal.inputs["speed_y"].text = "-5"
    modal.inputs["force_x"].text = "0"
    modal.inputs["force_y"].text = "0"
    modal.inputs["position_x"].text = "100"
    modal.inputs["position_y"].text = "100"
    modal.inputs["color"].text = "255,0,0"

    data = modal.get_data()

    assert data["d"] == "50"
    assert data["s"] == ("5", "-5")
    assert data["c"] == (255, 0, 0)


def test_single_input_valid_decimal():
    """
    Tests converting string input to Decimal in SingleInput class.
    """
    inp = SingleInput("Set", "Label")
    inp.visible = True
    inp.insert_data.text = "0.005"

    confirm_event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                       {"pos": (500, 375), "button": 1})

    result = inp.handle_event_time_step(confirm_event)
    assert result == Decimal("0.005")


def test_single_input_negative_rejection():
    """
    Tests if SingleInput rejects negative values for total time configuration.
    """
    inp = SingleInput("Set", "Label")
    inp.visible = True
    inp.insert_data.text = "-10.0"

    confirm_event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                       {"pos": (500, 375), "button": 1})

    result = inp.handle_event_total_time(confirm_event)
    assert result is None
    print("test_single_input_negative_rejection: OK")


def test_inspector_navigation_cycle():
    """
    Tests the Next/Previous cyclic navigation in ObjectInspector.
    """
    inspector = ObjectInspector(None)
    inspector.visible = True
    fake_balls = [1, 2, 3]

    next_click = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                    {"pos": (640, 390), "button": 1})
    prev_click = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                    {"pos": (330, 390), "button": 1})

    inspector.handle_event(next_click, fake_balls)
    assert inspector.current_idx == 1

    inspector.handle_event(prev_click, fake_balls)
    assert inspector.current_idx == 0

    inspector.handle_event(prev_click, fake_balls)
    assert inspector.current_idx == 2


def test_inspector_delete_action():
    """
    Tests if Delete button returns the correct index
    and resets inspector pointer.
    """
    inspector = ObjectInspector(None)
    inspector.visible = True
    fake_balls = [1, 2, 3, 4]

    inspector.current_idx = 2

    delete_click = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                      {"pos": (450, 390), "button": 1})

    result = inspector.handle_event(delete_click, fake_balls)

    assert result == 2
    assert inspector.current_idx == 0
