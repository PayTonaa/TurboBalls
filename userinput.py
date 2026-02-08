"""
Input box widget for text input in pygame.

This module provides InputBox class for handling text input from user.
"""

import pygame


class InputBox:
    """
    Text input box widget for pygame.

    Allows user to click and type text. Changes color when active.

    Attributes:
        rect (pygame.Rect): Input box rectangle.
        color_inactive (pygame.Color): Color when not active.
        color_active (pygame.Color): Color when active (focused).
        color (pygame.Color): Current color.
        text (str): Current text content.
        font (pygame.font.Font): Font for rendering text.
        txt_surface (pygame.Surface): Rendered text surface.
        active (bool): Whether input box is currently active (focused).
    """

    def __init__(self, x, y, w, h, font):
        """
        Initialize input box.

        Args:
            x (int): X position in pixels.
            y (int): Y position in pixels.
            w (int): Width in pixels.
            h (int): Height in pixels.
            font (pygame.font.Font): Font for text rendering.
        """
        self.rect = pygame.Rect(x, y, w, h)
        self.color_inactive = pygame.Color('gray')
        self.color_active = pygame.Color('dodgerblue2')
        self.color = self.color_inactive
        self.text = ''
        self.font = font
        self.txt_surface = self.font.render(self.text, True, (0, 0, 0))
        self.active = False

    def handle_event(self, event):
        """
        Handle pygame events for input box.

        Args:
            event (pygame.event.Event): Pygame event to process.

        Returns:
            str|None: Text content if Enter pressed, None otherwise.
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = not self.active
            else:
                self.active = False
            if self.active:
                self.color = self.color_active
            else:
                self.color = self.color_inactive

        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    print(self.text)
                    self.color = (0, 122, 0)
                    self.color_inactive = (0, 255, 0)
                    return self.text
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    self.text += event.unicode
                    if len(self.text) > 15:
                        self.text = self.text[:-1]
                self.txt_surface = self.font.render(
                    self.text, True, (0, 0, 0)
                )

    def draw(self, screen):
        """
        Draw input box on screen.

        Args:
            screen (pygame.Surface): Screen surface to draw on.
        """
        screen.blit(self.txt_surface, (self.rect.x+5, self.rect.y+5))
        pygame.draw.rect(screen, self.color, self.rect, 2)

    def reset(self):
        """Clear text and deactivate input box."""
        self.text = ""
        self.txt_surface = self.font.render(self.text, True, (0, 0, 0))
        self.active = False
        self.color = self.color_inactive
