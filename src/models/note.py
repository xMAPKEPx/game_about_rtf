import pygame
from src.models.player import GROUND_Y

class NoteModel:
    def __init__(self, x, y, width, height, color, points):
        self.points = points

        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = 5

        self.vel_y = 0
        self.gravity = 0.8
        self.jump_power = -15
        self.on_ground = False

    def update(self, dy, platforms):
        # 1. Вертикальное движение (гравитация)
        self.vel_y += self.gravity
        self.rect.y += self.vel_y

        # 2. Проверка столкновения с полом
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.vel_y = 0
            self.on_ground = True

        # 3. Проверка столкновения с платформой
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.vel_y > 0:
                    self.rect.bottom = platform.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = platform.bottom
                    self.vel_y = 0

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)