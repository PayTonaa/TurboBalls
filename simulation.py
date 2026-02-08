"""
Main simulation game loop and GUI management.

This module provides the SimulationGame class which acts as the central
controller for the application. It manages the Pygame window, handles
user input events, updates the physics simulation, and renders the
graphical user interface (GUI).
"""

from board import Board
from buttons import Button, BallModal, SingleInput, ObjectInspector
from physic_engine import PhysicEngine
from decimal import Decimal
import pygame
from sys import exit


class SimulationGame:
    """
    Main controller class for the Ball Crashing Simulation.

    This class encapsulates the game loop, state management, and UI rendering.
    It coordinates interactions between the Board (data model), the
    PhysicEngine (logic), and the User (input).

    Attributes:
        board (Board): The board instance containing ball data and boundaries.
        remaining_time (Decimal): Current simulation time remaining.
        time_step (Decimal): Time delta for each physics update step.
        total_time (Decimal): Total duration of the simulation.
        run (bool): Flag controlling the main application loop.
        move (bool): Flag controlling whether physics simulation is active.
        width (int): Window width in pixels.
        height (int): Window height in pixels.
        screen (pygame.Surface): The main Pygame display surface.
        clock (pygame.time.Clock): Clock for controlling frame rate.
        physic_engine (PhysicEngine): The physics simulation engine.
    """
    def __init__(self, board, time_step=Decimal('0.001'),
                 total_time=Decimal('10')):
        """
        Initialize the simulation game, load assets, and create UI components.

        Args:
            board (Board): Board instance with initial balls configuration.
            time_step (Decimal, optional): Physics time step in seconds.
                                         Defaults to 0.001.
            total_time (Decimal, optional): Total simulation
              duration in seconds, defaults to 10.
        """
        self.board = board
        self.remaining_time = Decimal(str(total_time))
        self.time_step = time_step
        self.total_time = total_time
        self.run = True
        self.move = False

        pygame.init()
        # futre -> resizable!!
        self.width, self.height = 1000, 950
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Balls simulator")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font("fonts/Pixeltype.ttf", 50)
        image = "textures/background.jpg"
        self.bg_image = pygame.image.load(image).convert_alpha()
        self.background = pygame.transform.scale(self.bg_image,
                                                 (self.width, self.height))

        self.title_surf = self.font.render("Ball crashing simulation",
                                           False, "Black").convert_alpha()
        self.title_rect = self.title_surf.get_rect(center=(self.width//2, 50))

        self.physic_engine = PhysicEngine(self.board.get_balls(),
                                          self.board.ppm)

        self.init_ui()

    def init_ui(self):
        """
        Initialize all UI components, buttons, and modal windows.

        Initalizies buttons for controlling the simulation (start, stop, reset,
        quit), inputs for configuration (PPM, time step, total time), and
        modals for adding/removing balls. Sets their positions, colors, and
        labels.
        """
        self.modal = BallModal(self.font)
        self.ppm_input = SingleInput("SET", "pixels per meter:")
        self.inspector = ObjectInspector("fonts/Pixeltype.ttf")
        self.time_step_input = SingleInput("SET", "Time step (seconds):")
        self.total_time_input = SingleInput("SET", "Total time (seconds):")

        self.btn_add_ball = Button("Add Ball", 850, 150, 120, 40,
                                   (255, 255, 255), (200, 200, 200), None, 25)
        self.btn_remove_ball = Button("Remove Ball", 850, 200, 120, 40,
                                      (255, 0, 0), (200, 200, 200), None, 25)

        self.btn_start = Button("Start", 850, 250, 120, 40, (0, 255, 0),
                                (200, 200, 200), None, 25)
        self.btn_stop = Button("Stop", 850, 300, 120, 40, (255, 0, 0),
                               (200, 200, 200), None, 25)
        self.btn_reset = Button("Reset", 850, 350, 120, 40, (255, 255, 0),
                                (200, 200, 200), None, 25)
        self.btn_quit = Button("Quit", 850, 700, 125, 50, (255, 0, 0),
                               (255, 255, 255), "fonts/Pixeltype.ttf", 25)

        self.btn_ppm = Button("PPM", 850, 400, 120, 40, (255, 255, 255),
                              (200, 200, 200), None, 25)
        self.btn_time_step = Button("Time Step", 850, 450, 120, 40,
                                    (200, 200, 255), (150, 150, 255), None, 20)
        self.btn_total_time = Button("Total Time", 850, 500, 120, 40, (
                                    200, 200, 255), (150, 150, 255), None, 20)

    def reset_simulation(self):
        """
        Reset the simulation state.

        Restores the remaining time to total_time, clears all balls from the
        board, and updates the physics engine state.

        Used when the 'Reset' button is clicked or when PPM changes.
        """
        self.move = False
        self.remaining_time = Decimal(str(self.total_time))
        self.board.remove_all_balls()
        self.physic_engine.balls = self.board.get_balls()
        print("Simulation resetted")

    def handle_events(self):
        """
        Process all Pygame events in the main loop.

        Iterates through the event queue and delegates specific event types
        (clicks, input) to specialized handler methods.
        """
        for event in pygame.event.get():
            self.handle_global_events(event)
            self.handle_ppm_events(event)
            self.handle_time_config_events(event)
            self.handle_ball_management_events(event)

    def handle_global_events(self, event):
        """
        Handle global events.

        Args:
            event (pygame.event.Event): The event to process.
        """
        if event.type == pygame.QUIT:
            self.run = False
            pygame.quit()
            exit()

        if self.btn_quit.is_clicked(event):
            self.run = False
            pygame.quit()
            exit()

        if self.btn_start.is_clicked(event):
            self.move = True

        if self.btn_stop.is_clicked(event):
            self.move = False

        if self.btn_reset.is_clicked(event):
            self.reset_simulation()

    def handle_ppm_events(self, event):
        """
        Handle events related to Pixels Per Meter (PPM) configuration.

        Updates the PPM value in Board and PhysicEngine if changed.
        Resets the simulation upon change to ensure boundary consistency.

        Args:
            event (pygame.event.Event): The event to process.
        """
        if self.btn_ppm.is_clicked(event):
            self.ppm_input.visible = not self.ppm_input.visible

        if self.ppm_input.handle_event(event) is not None:
            new_ppm_str = self.ppm_input.handle_event_ppm(event)
            try:
                new_val = int(new_ppm_str)
                self.board.update_ppm(new_val)
                self.physic_engine.update_ppm(new_val)
                self.reset_simulation()
                print(f"Updated PPM to {new_val}")
            except Exception as e:
                print(f"Invalid PPM value: {e}")

    def handle_time_config_events(self, event):
        """
        Handle events for Time Step and Total Time configuration.

        Args:
            event (pygame.event.Event): The event to process.
        """
        if self.btn_time_step.is_clicked(event):
            self.time_step_input.visible = not self.time_step_input.visible

        new_step = self.time_step_input.handle_event_time_step(event)
        if new_step is not None:
            if new_step <= Decimal('0'):
                print("Time step must be positive!")
            else:
                self.time_step = new_step
                print(f"Time step set to: {self.time_step} seconds")

        if self.btn_total_time.is_clicked(event):
            self.total_time_input.visible = not self.total_time_input.visible

        new_total = self.total_time_input.handle_event_total_time(event)
        if new_total is not None:
            if new_total <= Decimal('0'):
                print("Total time must be positive!")
            else:
                self.total_time = new_total
                self.remaining_time = new_total
                print(f"Total simulation time set to: {self.total_time}s")

    def handle_ball_management_events(self, event):
        """
        Handle events for adding and removing balls.

        Manages the 'Add Ball' modal and the 'Object Inspector' for removal.

        Args:
            event (pygame.event.Event): The event to process.
        """
        if self.btn_add_ball.is_clicked(event):
            self.modal.visible = not self.modal.visible

        new_ball_data = self.modal.handle_event(event)
        if new_ball_data:
            print("Creating ball with data", new_ball_data)
            self.board.add_ball(new_ball_data)
            self.physic_engine.balls = self.board.get_balls()

        if self.btn_remove_ball.is_clicked(event):
            if len(self.board.balls) > 0:
                self.inspector.visible = not self.inspector.visible
            else:
                print("No balls in simulation")

        idx_to_remove = self.inspector.handle_event(event, self.board.balls)
        if idx_to_remove is not None:
            removed_ball = self.board.balls[idx_to_remove]
            self.board.remove_ball(removed_ball)
            self.physic_engine.balls = self.board.get_balls()
            print(f"Deleted ball at index: {idx_to_remove}")

    def update_physics(self):
        """
        Update the physics simulation state.

        advances the simulation by `time_step` if the simulation is running
        (`move` is True) and time remains. Ensures we do not overshoot
        the remaining time.
        """
        if self.remaining_time > 0 and self.move:
            step = min(self.remaining_time, self.time_step)

            self.physic_engine.move_balls(step)
            self.remaining_time -= step

            if int(self.remaining_time * 1000) % 60 == 0:
                print(f"r: {self.remaining_time:.3f}s, s: {self.time_step}s")

    def draw(self):
        """
        Render the entire game scene to the window.

        Draws components in layer order:
        1. Background
        2. Balls (Board)
        3. Static Text
        4. Standard Buttons
        5. Modals and Input Fields (Top layer)
        6. Object Inspector (Highest priority)
        """
        self.screen.blit(self.background, (0, 0))

        self.board.display_balls()
        self.board.draw(self.screen)

        self.screen.blit(self.title_surf, self.title_rect)

        self.btn_add_ball.draw(self.screen)
        self.btn_remove_ball.draw(self.screen)
        self.btn_start.draw(self.screen)
        self.btn_stop.draw(self.screen)
        self.btn_reset.draw(self.screen)
        self.btn_quit.draw(self.screen)
        self.btn_ppm.draw(self.screen)
        self.btn_time_step.draw(self.screen)
        self.btn_total_time.draw(self.screen)

        self.modal.draw(self.screen)
        self.ppm_input.draw(self.screen)
        self.time_step_input.draw(self.screen)
        self.total_time_input.draw(self.screen)
        self.inspector.draw(self.screen, self.board.balls)

        pygame.display.update()

    def run_game(self):
        """
        Execute the main game loop.

        Runs continuously until `self.run` is set to False (via Quit).
        Manages the sequence of event handling, physics updates, and rendering
        at a capped frame rate (60 FPS).
        """
        while self.run:
            self.handle_events()
            self.update_physics()
            self.draw()
            self.clock.tick(60)


if __name__ == "__main__":
    game_board = Board(ppm=200)

    sim = SimulationGame(game_board, time_step=Decimal('0.001'),
                         total_time=Decimal('10'))
    sim.run_game()
