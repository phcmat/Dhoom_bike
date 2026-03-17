# game.py
import random
import pygame
import config
from sprites import Bike, Car
import audio
from gyro_receiver import PhoneControls

def lane_centers():
    road_w = config.ROAD_RIGHT - config.ROAD_LEFT
    lane_w = road_w / config.LANES
    return [int(config.ROAD_LEFT + lane_w * (i + 0.5)) for i in range(config.LANES)]

LANE_X = lane_centers()

def draw_road(screen, scroll_y: int):
    screen.fill((30, 120, 30))
    pygame.draw.rect(
        screen,
        (45, 45, 45),
        (config.ROAD_LEFT, 0, config.ROAD_RIGHT - config.ROAD_LEFT, config.HEIGHT),
    )
    pygame.draw.line(screen, (240, 240, 240), (config.ROAD_LEFT, 0), (config.ROAD_LEFT, config.HEIGHT), 4)
    pygame.draw.line(screen, (240, 240, 240), (config.ROAD_RIGHT, 0), (config.ROAD_RIGHT, config.HEIGHT), 4)

    lane_w = (config.ROAD_RIGHT - config.ROAD_LEFT) / config.LANES
    for i in range(1, config.LANES):
        x = int(config.ROAD_LEFT + lane_w * i)
        y = -(config.LANE_LINE_DASH_H + config.LANE_LINE_GAP)
        while y < config.HEIGHT + 60:
            yy = y + (scroll_y % (config.LANE_LINE_DASH_H + config.LANE_LINE_GAP))
            pygame.draw.rect(screen, (230, 230, 230), (x - 3, yy, 6, config.LANE_LINE_DASH_H))
            y += (config.LANE_LINE_DASH_H + config.LANE_LINE_GAP)

def countdown(screen, clock, bigfont) -> bool:
    start_t = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start_t < 650:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return False
        screen.fill((10, 10, 10))
        t = bigfont.render("START", True, (245, 245, 245))
        screen.blit(t, t.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2)))
        pygame.display.flip()
        clock.tick(60)

    for num in (3, 2, 1):
        start_t = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start_t < 700:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return False
            screen.fill((10, 10, 10))
            t = bigfont.render(str(num), True, (245, 245, 245))
            screen.blit(t, t.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2)))
            pygame.display.flip()
            clock.tick(60)
    return True

def run_game(screen, clock, font, bigfont, bike_img, car_img, saved_highscore: int):
    # Ensure countdown failure returns 3 values
    if not countdown(screen, clock, bigfont):
        return "quit", 0, saved_highscore

    all_sprites = pygame.sprite.Group()
    cars = pygame.sprite.Group()
    bike = Bike(bike_img)
    all_sprites.add(bike)

    score = 0
    scroll_y = 0
    last_spawn = 0
    start_highscore = saved_highscore
    new_highscore_played = False

    # Initialize PhoneControls
    phone = PhoneControls(
        port=5006,               # Matches your UDP listener log
        smoothing=0.65,
        deadzone_deg=1.0,
        roll_threshold_deg=5.0,
        pitch_threshold_deg=4.0,
        invert_roll=False,
        invert_pitch=True,
        debug=False
    )

    try:
        running = True
        while running:
            clock.tick(config.FPS)
            scroll_y += config.ROAD_SCROLL_SPEED

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit", score, saved_highscore
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu", score, saved_highscore
                    if event.key == pygame.K_r: # Recenter phone tilt
                        phone.recenter()

            keys = pygame.key.get_pressed()
            p_left, p_right, p_up, p_down = phone.get_buttons()

            # Input combination
            left = (keys[pygame.K_LEFT] or keys[pygame.K_a]) or p_left
            right = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) or p_right
            up = (keys[pygame.K_UP] or keys[pygame.K_w]) or p_up
            down = (keys[pygame.K_DOWN] or keys[pygame.K_s]) or p_down

            # Movement
            dx = 0
            dy = 0
            if left: dx -= config.BIKE_SPEED_X
            if right: dx += config.BIKE_SPEED_X
            if up: dy -= config.BIKE_SPEED_Y
            if down: dy += config.BIKE_SPEED_Y

            bike.rect.x += dx
            bike.rect.y += dy

            # Boundary Clamping
            bike.rect.left = max(bike.rect.left, config.ROAD_LEFT)
            bike.rect.right = min(bike.rect.right, config.ROAD_RIGHT)
            bike.rect.top = max(bike.rect.top, config.BIKE_MIN_Y)
            bike.rect.bottom = min(bike.rect.bottom, config.BIKE_MAX_Y)

            if hasattr(bike, "hitbox"):
                bike.hitbox.center = bike.rect.center

            audio.engine_set_accelerating(up)

            # Spawn Obstacles
            now = pygame.time.get_ticks()
            if now - last_spawn > config.SPAWN_COOLDOWN_MS:
                last_spawn = now
                x = random.choice(LANE_X)
                speed = random.randint(config.OBSTACLE_MIN_SPEED, config.OBSTACLE_MAX_SPEED)
                car = Car(car_img, x, speed)
                all_sprites.add(car)
                cars.add(car)

            cars.update()

            # Collision Detection
            for car in cars:
                crashed = False
                if hasattr(bike, "hitbox") and hasattr(car, "hitbox"):
                    crashed = bike.hitbox.colliderect(car.hitbox)
                else:
                    crashed = bike.rect.colliderect(car.rect)

                if crashed:
                    audio.play_death()
                    audio.stop_engine()
                    return "crash", score, saved_highscore

            # Score logic
            score += 1
            if (not new_highscore_played) and (score > start_highscore):
                new_highscore_played = True
                audio.play_highscore()

            saved_highscore = max(saved_highscore, score)

            # Rendering
            draw_road(screen, scroll_y)
            all_sprites.draw(screen)

            screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (12, 12))
            screen.blit(font.render(f"High: {saved_highscore}", True, (255, 255, 255)), (12, 40))
            screen.blit(font.render("ESC: Menu | R: Recenter", True, (255, 255, 255)), (12, 68))

            pygame.display.flip()

    finally:
        # Cleanup phone port even if code crashes
        phone.close()

    # Fallback return to prevent "None is not iterable"
    return "menu", score, saved_highscore