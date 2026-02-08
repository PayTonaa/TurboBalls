"""
GUI components for user interaction.

This module defines Button, BallModal, SingleInput, ObjectInspector classes for
handling user input and displaying interactive UI elements in pygame.
"""

import pygame
from userinput import InputBox
from object import Ball
from decimal import Decimal


class Button:
    """
    Clickable button widget for pygame.

    Displays a button with text that changes color on hover and
    can detect mouse clicks.

    Attributes:
        rect (pygame.Rect): Button rectangle defining position and size.
        color (tuple[int, int, int]): Normal button color (RGB).
        hover_color (tuple[int, int, int]): Color when mouse hovers (RGB).
        font (pygame.font.Font): Font for button text.
        text_surf (pygame.Surface): Rendered text surface.
        text_rect (pygame.Rect): Rectangle for text positioning.
    """

    def __init__(self, text, x, y, width, height, color, hover_color,
                 font_path, f_size):
        """
        Initialize a new button.

        Args:
            text (str): Button text to display.
            x (int): X position in pixels.
            y (int): Y position in pixels.
            width (int): Button width in pixels.
            height (int): Button height in pixels.
            color (tuple[int, int, int]): Normal color (RGB).
            hover_color (tuple[int, int, int]): Hover color (RGB).
            font_path (str|None): Path to font file, or None for system font.
            f_size (int): Font size in pixels.
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.hover_color = hover_color

        try:
            self.font = pygame.font.Font(font_path, f_size)
        except (FileNotFoundError, TypeError):
            self.font = pygame.font.SysFont("Arial", f_size)

        self.text_surf = self.font.render(text, True, "Black")
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    def draw(self, screen):
        """
        Draw button on screen with hover effect.

        Args:
            screen (pygame.Surface): Screen surface to draw on.
        """
        mouse_pos = pygame.mouse.get_pos()

        # Change color if mouse is over button
        c = (self.hover_color if self.rect.collidepoint(mouse_pos)
             else self.color)

        pygame.draw.rect(screen, c, self.rect, border_radius=12)
        screen.blit(self.text_surf, self.text_rect)

    def is_clicked(self, event):
        """
        Check if button was clicked in this event.

        Args:
            event (pygame.event.Event): Pygame event to check.

        Returns:
            bool: True if button was clicked (left mouse button).
        """
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and
                self.rect.collidepoint(event.pos))


class BallModal:
    """
    Modal dialog for creating new balls.

    Displays input fields for all ball properties and creates
    a Ball object when user clicks "INSERT".

    Attributes:
        visible (bool): Whether modal is currently visible.
        rect (pygame.Rect): Modal window rectangle.
        font_label (pygame.font.Font): Font for labels.
        inputs (dict[str, InputBox]): Dictionary of input boxes by field name.
        insert_btn (Button): Button to create ball.
    """

    def __init__(self, font_path):
        """
        Initialize ball creation modal.

        Args:
            font_path: Path to font file for button text.
        """
        self.visible = False
        self.rect = pygame.Rect(300, 150, 400, 500)
        self.font_label = pygame.font.SysFont("Arial", 20)

        self.inputs = {
            "diameter": InputBox(530, 210, 140, 30, self.font_label),
            "weight": InputBox(530, 250, 140, 30, self.font_label),
            "speed_x": InputBox(530, 290, 65, 30, self.font_label),
            "speed_y": InputBox(605, 290, 65, 30, self.font_label),
            "force_x": InputBox(530, 330, 65, 30, self.font_label),
            "force_y": InputBox(605, 330, 65, 30, self.font_label),
            "position_x": InputBox(530, 370, 65, 30, self.font_label),
            "position_y": InputBox(605, 370, 65, 30, self.font_label),
            "color": InputBox(530, 410, 140, 30, self.font_label)
        }

        self.insert_btn = Button("INSERT", 425, 520, 150, 50,
                                 (0, 180, 0), (0, 255, 0), font_path, 25)

    def reset_all(self):
        """Clear all input fields."""
        for box in self.inputs.values():
            box.reset()

    def handle_event(self, event):
        """
        Handle pygame events for the modal.

        Args:
            event (pygame.event.Event): Pygame event to process.

        Returns:
            Ball|None: New Ball object if created, None otherwise.
        """
        if not self.visible:
            return None

        for box in self.inputs.values():
            box.handle_event(event)

        if self.insert_btn.is_clicked(event):
            data = self.get_data()
            if data:
                new_ball = self.create_ball(data)
                self.reset_all()
                self.visible = False
                return new_ball

        return None

    def create_ball(self, data):
        """
        Create Ball object from input data.

        Args:
            data (dict): Dictionary with ball properties:
                - "d": diameter (str)
                - "w": weight (str)
                - "s": speed tuple (str, str)
                - "f": force tuple (str, str)
                - "p": position tuple (str, str)
                - "c": color tuple (int, int, int)

        Returns:
            Ball: New Ball object.
        """
        ball = Ball(
            diameter=data["d"],
            weight=data["w"],
            speed=data["s"],
            force=data["f"],
            position=data["p"],
            color=data["c"]
        )
        print("Created Ball:", ball)
        return ball

    def get_data(self):
        """
        Extract data from input fields.

        Returns:
            dict|None: Dictionary with ball data, or None if invalid.

        Note:
            Color format: "r,g,b" (e.g., "255,0,0" for red)
        """
        try:
            return {
                "d": self.inputs["diameter"].text,
                "w": self.inputs["weight"].text,
                "s": ((self.inputs["speed_x"].text),
                      (self.inputs["speed_y"].text)),
                "f": ((self.inputs["force_x"].text),
                      (self.inputs["force_y"].text)),
                "p": ((self.inputs["position_x"].text),
                      (self.inputs["position_y"].text)),
                "c": tuple(map(int, self.inputs["color"].text.split(',')))
            }
        except Exception as e:
            print("Błędne dane w polach!", e)
            self.reset_all()
            return None

    def draw(self, screen):
        """
        Draw modal window and all input fields.

        Args:
            screen (pygame.Surface): Screen surface to draw on.
        """
        if not self.visible:
            return

        pygame.draw.rect(screen, (200, 200, 200), self.rect,
                         border_radius=15)
        pygame.draw.rect(screen, (0, 0, 0), self.rect, 2,
                         border_radius=15)

        for name, box in self.inputs.items():

            show_label = True
            label_text = f"{name.capitalize()}:"

            if name == "speed_x":
                label_text = "Speed (x, y):"
            elif name == "force_x":
                label_text = "Force (x, y):"
            elif name == "position_x":
                label_text = "Position (x, y):"
            elif name in ["speed_y", "force_y", "position_y"]:
                show_label = False

            if show_label:
                lbl = self.font_label.render(label_text, True, (0, 0, 0))
                screen.blit(lbl, (self.rect.x + 20, box.rect.y + 5))

            box.draw(screen)

        self.insert_btn.draw(screen)


class SingleInput:
    """
    Single input dialog for simple text input.

    Used for PPM, time step, total time, and ball removal index.

    Attributes:
        visible (bool): Whether dialog is currently visible.
        rectangle (pygame.Rect): Dialog window rectangle.
        button (Button): Submit button.
        insert_data (InputBox): Text input box.
        message (str): Label message to display.
    """

    def __init__(self, buttn_text, message):
        """
        Initialize single input dialog.

        Args:
            buttn_text (str): Text for submit button.
            message (str): Label message to display above input.
        """
        self.visible = False
        self.rectangle = pygame.Rect(300, 150, 400, 300)
        self.button = Button(buttn_text, 425, 350, 150, 50,
                             (180, 0, 0), (255, 0, 0),
                             "fonts/Pixeltype.ttf", 25)
        self.insert_data = InputBox(530, 250, 140, 30,
                                    pygame.font.SysFont("Arial", 20))
        self.message = message

    def draw(self, screen):
        """
        Draw dialog window and input field.

        Args:
            screen (pygame.Surface): Screen surface to draw on.
        """
        if not self.visible:
            return

        pygame.draw.rect(screen, (200, 200, 200), self.rectangle,
                         border_radius=15)
        pygame.draw.rect(screen, (0, 0, 0), self.rectangle, 2,
                         border_radius=15)

        lbl = pygame.font.SysFont("Arial", 20).render(self.message, True,
                                                      (0, 0, 0))
        screen.blit(lbl, (self.rectangle.x + 20,
                          self.insert_data.rect.y + 5))

        self.insert_data.draw(screen)
        self.button.draw(screen)

    def handle_event(self, event):
        """
        Handle pygame events for the dialog.

        Args:
            event (pygame.event.Event): Pygame event to process.

        Returns:
            bool|None: True if button clicked and input not empty,
                None otherwise.
        """
        if not self.visible:
            return None

        self.insert_data.handle_event(event)
        if self.button.is_clicked(event):
            if self.insert_data.text:
                return True

        return None

    def handle_event_ppm(self, event):
        """
        Handle event for PPM input (returns integer).

        Args:
            event (pygame.event.Event): Pygame event to process.

        Returns:
            int|None: PPM value, or None if invalid/cancelled.
        """
        if self.handle_event(event) is not None:
            try:
                ppm_value = int(self.insert_data.text)
                self.insert_data.reset()
                self.visible = False
                return ppm_value
            except ValueError:
                print("Invalid PPM input!")
                self.insert_data.reset()
                return None

        return None

    def handle_event_time_step(self, event):
        """
        Handle event for time step input (returns Decimal).

        Args:
            event (pygame.event.Event): Pygame event to process.

        Returns:
            Decimal|None: Time step in seconds, or None if invalid/cancelled.

        Raises:
            ValueError: If time step is not positive.
        """
        if self.handle_event(event) is not None:
            try:
                time_step = Decimal(self.insert_data.text.strip())
                if time_step <= Decimal('0'):
                    raise ValueError("Time step must be positive!")

                self.insert_data.reset()
                self.visible = False
                return time_step
            except (ValueError, Exception) as e:
                print(f"Invalid time step input! {e}")
                self.insert_data.reset()
                return None

        return None

    def handle_event_total_time(self, event):
        """
        Handle event for total time input (returns Decimal).

        Args:
            event (pygame.event.Event): Pygame event to process.

        Returns:
            Decimal|None: Total time in seconds, or None if invalid/cancelled.

        Raises:
            ValueError: If total time is not positive.
        """
        if self.handle_event(event) is not None:
            try:
                total_time = Decimal(self.insert_data.text.strip())
                if total_time <= Decimal('0'):
                    raise ValueError("Total time must be positive!")

                self.insert_data.reset()
                self.visible = False
                return total_time
            except (ValueError, Exception) as e:
                print(f"Invalid total time input! {e}")
                self.insert_data.reset()
                return None

        return None

    def __str__(self):
        """
        String representation of single input dialog.

        Returns:
            str: Human-readable description.
        """
        return f"SingleInput(visible={self.visible}, message='{self.message}')"

    def __repr__(self):
        """
        Developer-friendly representation.

        Returns:
            str: Detailed representation for debugging.
        """
        msg = self.message
        vis = self.visible
        return f"SingleInput(message='{msg}', visible={vis!r})"


class ObjectInspector:
    """
    Interactive object management panel for the simulation.

    Allows the user to visually browse the list of active balls,
    identify them through color previews, and safely remove selected
    objects without the need for manual text input.

    Attributes:
        visible (bool): Whether the panel is currently displayed on screen.
        current_idx (int): The index of the ball currently being inspected.
        rect (pygame.Rect): Rectangle defining the position and size of the
        inspector window.
        prev_btn (Button): Navigation button to view the previous object.
        next_btn (Button): Navigation button to view the next object.
        delete_btn (Button): Action button to confirm the removal of
        the selected ball.
    """
    def __init__(self, font_path):
        """
        Initialize the object inspector with navigation and action buttons.

        Args:
            font_path (str): Path to the font file used for button text.
        """
        self.visible = False
        self.current_idx = 0
        self.rect = pygame.Rect(300, 200, 400, 250)

        self.prev_btn = Button("<", 320, 380, 50, 40, (150, 150, 150),
                               (200, 200, 200), font_path, 25)
        self.next_btn = Button(">", 630, 380, 50, 40, (150, 150, 150),
                               (200, 200, 200), font_path, 25)
        self.delete_btn = Button("DELETE", 400, 375, 200, 50,
                                 (180, 0, 0), (255, 0, 0), font_path, 20)

    def draw(self, screen, balls):
        """
        Draw the graphical interface of the inspector on the screen.

        Displays the ball ID and a dynamic color preview. If the ball list
        is empty, the panel automatically hides itself.

        Args:
            screen (pygame.Surface): The surface to draw the panel onto.
            balls (list[Ball]): Current list of balls retrieved from the
            Board object.
        """
        if not self.visible or not balls:
            self.visible = False
            return

        if self.current_idx >= len(balls):
            self.current_idx = 0

        pygame.draw.rect(screen, (220, 220, 220), self.rect, border_radius=15)
        pygame.draw.rect(screen, (0, 0, 0), self.rect, 2, border_radius=15)

        ball = balls[self.current_idx]
        #  just checoking if it is working
        font = pygame.font.SysFont("Arial", 22, bold=True)

        txt_idx = font.render(f"ID: {self.current_idx}", True, (0, 0, 0))
        screen.blit(txt_idx, (self.rect.x + 20, self.rect.y + 20))

        pygame.draw.circle(screen, ball.color,
                           (self.rect.centerx, self.rect.y + 100), 40)
        pygame.draw.circle(screen, (0, 0, 0),
                           (self.rect.centerx, self.rect.y + 100), 40, 2)

        self.prev_btn.draw(screen)
        self.next_btn.draw(screen)
        self.delete_btn.draw(screen)

    def handle_event(self, event, balls):
        """
        Handle mouse events for navigation and object removal.

        Uses cyclic logic (modulo) to loop through the object list.

        Args:
            event (pygame.event.Event): Pygame event to process.
            balls (list[Ball]): List of balls used for index validation.

        Returns:
            int|None: The index of the ball to be removed if DELETE is clicked,
                     otherwise None.
        """
        if not self.visible or not balls:
            return None

        #  %len(balls) to create infinite loop gallery effect
        if self.prev_btn.is_clicked(event):
            self.current_idx = (self.current_idx - 1) % len(balls)

        if self.next_btn.is_clicked(event):
            self.current_idx = (self.current_idx + 1) % len(balls)

        if self.delete_btn.is_clicked(event):
            to_remove = self.current_idx
            self.current_idx = 0
            return to_remove

        return None
