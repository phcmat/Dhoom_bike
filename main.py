# main.py
import os
import pygame

import config
import audio
from utils import load_highscore, save_highscore
from ui import menu_screen, highscore_screen
from game import run_game

def load_image(path):
    return pygame.image.load(path).convert_alpha()

def main():
    pygame.init()

    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    pygame.display.set_caption("Motorcycle Game")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 24, bold=True)
    bigfont = pygame.font.SysFont("arial", 48, bold=True)

    assets = os.path.join(os.path.dirname(__file__), "assets")
    bike_img = load_image(os.path.join(assets, "bike.png"))
    car_img = load_image(os.path.join(assets, "car.png"))

    saved_highscore = load_highscore()

    audio.start_music()
    audio.engine_set_accelerating(False)

    state = "menu"

    while True:
        if state == "menu":
            action = menu_screen(
                screen,
                clock,
                font,
                bigfont,
                saved_highscore,
                audio.music_on,
                audio.sound_on,
            )

            if action == "quit":
                break
            if action == "highscore":
                state = "highscore"
            if action == "toggle_music":
                audio.toggle_music()
            if action == "toggle_sound":
                audio.toggle_sound()
            if action == "start":
                state = "play"

        elif state == "highscore":
            action = highscore_screen(screen, clock, font, bigfont, saved_highscore)
            if action == "quit":
                break
            state = "menu"

        elif state == "play":
            result, score, saved_highscore = run_game(
                screen, clock, font, bigfont, bike_img, car_img, saved_highscore
            )
            save_highscore(saved_highscore)
            state = "menu"

    pygame.quit()

if __name__ == "__main__":
    main()
