# ui.py
import pygame
import config

class Button:
    def __init__(self, text, center, size=(280, 55)):
        self.text = text
        self.rect = pygame.Rect(0, 0, size[0], size[1])
        self.rect.center = center

    def draw(self, screen, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        bg = (70, 70, 70) if hovered else (40, 40, 40)

        pygame.draw.rect(screen, bg, self.rect, border_radius=10)
        pygame.draw.rect(screen, (220, 220, 220), self.rect, 2, border_radius=10)

        label = font.render(self.text, True, (245, 245, 245))
        screen.blit(label, label.get_rect(center=self.rect.center))


def menu_screen(screen, clock, font, bigfont, highscore, music_on, sound_on):
    start_btn = Button("Start Game", (config.WIDTH // 2, 300))
    hs_btn = Button("High Score", (config.WIDTH // 2, 370))
    music_btn = Button("Music: ON", (config.WIDTH // 2, 440))
    sound_btn = Button("Sound: ON", (config.WIDTH // 2, 510))
    quit_btn = Button("Quit", (config.WIDTH // 2, 580))

    while True:
        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if start_btn.rect.collidepoint(mouse):
                    return "start"
                if hs_btn.rect.collidepoint(mouse):
                    return "highscore"
                if music_btn.rect.collidepoint(mouse):
                    return "toggle_music"
                if sound_btn.rect.collidepoint(mouse):
                    return "toggle_sound"
                if quit_btn.rect.collidepoint(mouse):
                    return "quit"

        screen.fill((12, 12, 12))

        title = bigfont.render("Motorcycle Game", True, (245, 245, 245))
        screen.blit(title, title.get_rect(center=(config.WIDTH // 2, 140)))

        hs = font.render(f"Saved High Score: {highscore}", True, (245, 245, 245))
        screen.blit(hs, hs.get_rect(center=(config.WIDTH // 2, 200)))

        music_btn.text = f"Music: {'ON' if music_on else 'OFF'}"
        sound_btn.text = f"Sound: {'ON' if sound_on else 'OFF'}"

        start_btn.draw(screen, font, mouse)
        hs_btn.draw(screen, font, mouse)
        music_btn.draw(screen, font, mouse)
        sound_btn.draw(screen, font, mouse)
        quit_btn.draw(screen, font, mouse)

        pygame.display.flip()
        clock.tick(60)


def highscore_screen(screen, clock, font, bigfont, highscore):
    back_btn = Button("Back", (config.WIDTH // 2, 580))

    while True:
        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_btn.rect.collidepoint(mouse):
                    return "back"

        screen.fill((12, 12, 12))

        title = bigfont.render("High Score", True, (245, 245, 245))
        screen.blit(title, title.get_rect(center=(config.WIDTH // 2, 220)))

        value = bigfont.render(str(highscore), True, (245, 245, 245))
        screen.blit(value, value.get_rect(center=(config.WIDTH // 2, 300)))

        back_btn.draw(screen, font, mouse)

        pygame.display.flip()
        clock.tick(60)
