# sprites.py
import pygame
import config

class Bike(pygame.sprite.Sprite):
    def __init__(self, image: pygame.Surface):
        super().__init__()
        self.image = pygame.transform.smoothscale(image, config.BIKE_SIZE)
        self.rect = self.image.get_rect()
        self.rect.centerx = (config.ROAD_LEFT + config.ROAD_RIGHT) // 2
        self.rect.centery = config.BIKE_MAX_Y
        self.hitbox = self.rect.inflate(-50, -50)

    def update(self, keys):
        dx = 0
        dy = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= config.BIKE_SPEED_X
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += config.BIKE_SPEED_X
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= config.BIKE_SPEED_Y
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += config.BIKE_SPEED_Y

        self.rect.x += dx
        self.rect.y += dy

        # Constrain bike fully inside the road (prevents going into green area)
        if self.rect.left < config.ROAD_LEFT:
            self.rect.left = config.ROAD_LEFT
        if self.rect.right > config.ROAD_RIGHT:
            self.rect.right = config.ROAD_RIGHT

        # Constrain vertical movement
        if self.rect.top < config.BIKE_MIN_Y:
            self.rect.top = config.BIKE_MIN_Y
        if self.rect.bottom > config.BIKE_MAX_Y:
            self.rect.bottom = config.BIKE_MAX_Y

        self.hitbox.center = self.rect.center


class Car(pygame.sprite.Sprite):
    def __init__(self, image: pygame.Surface, centerx: int, speed: int):
        super().__init__()
        self.image = pygame.transform.smoothscale(image, config.CAR_SIZE)
        self.rect = self.image.get_rect()
        self.rect.centerx = centerx
        self.rect.bottom = -10
        self.speed = speed
        self.hitbox = self.rect.inflate(-110, -90)

    def update(self):
        self.rect.y += self.speed
        self.hitbox.center = self.rect.center
        if self.rect.top > config.HEIGHT + 50:
            self.kill()
