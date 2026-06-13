# main.py
import pygame, sys
from settings import *
from db import init_db
from menu import Menu
from game import Game
from logger_setup import get_logger

logger = get_logger("main")

def main():
    pygame.init()
    pygame.display.set_caption("Viajante Espacial")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    font = pygame.font.SysFont("Arial", 24)
    clock = pygame.time.Clock()

    pygame.mixer.music.load("sounds/musica.mp3")
    pygame.mixer.music.set_volume(0.1)
    pygame.mixer.music.play(-1)


    init_db()
    menu = Menu(screen, font)

    while True:
        action = menu.main_menu()
        if not action:
            continue
        if action[0] == "quit":
            break
        if action[0] == "start":
            _, player_name, difficulty = action
            game = Game(screen, player_name, difficulty)
            game.run()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
