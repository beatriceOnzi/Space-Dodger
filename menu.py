# menu.py
import pygame
from settings import WIDTH, HEIGHT, DIFFICULTY_NORMAL, DIFFICULTY_HARD
from db import get_top_scores
from logger_setup import get_logger

logger = get_logger("menu")

class Menu:
    def __init__(self, screen, font):
        self.screen = screen
        self.font = font
        self.selected_difficulty = DIFFICULTY_NORMAL

    def draw_text_center(self, text, size, y, color=(255,255,255)):
        f = pygame.font.SysFont("Arial", size)
        surf = f.render(text, True, color)
        rect = surf.get_rect(center=(WIDTH//2, y))
        self.screen.blit(surf, rect)

    def input_player_name(self):
        clock = pygame.time.Clock()
        name = ""
        base_font = pygame.font.SysFont("Arial", 28)
        instruction = "Digite seu nome e pressione ENTER (obrigatório):"
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if name.strip() != "":
                            return name.strip()
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    else:
                        if len(name) < 16:
                            name += event.unicode

            self.screen.fill((10,10,30))
            self.draw_text_center("Iniciar Jogo", 42, 120)
            self.draw_text_center(instruction, 20, 200)
            input_rect = pygame.Rect(WIDTH//2 - 160, 240, 320, 40)
            pygame.draw.rect(self.screen, (255,255,255), input_rect, 2)
            txt_surface = base_font.render(name, True, (255,255,255))
            self.screen.blit(txt_surface, (input_rect.x+8, input_rect.y+6))
            self.draw_text_center("Enter para confirmar - Esc para voltar", 18, HEIGHT-40, (200,200,200))
            pygame.display.flip()
            clock.tick(30)

    def show_ranking(self):
        try:
            rows = get_top_scores(10)
        except Exception as e:
            logger.exception("Erro ao carregar ranking: %s", e)
            rows = []
        running = True
        clock = pygame.time.Clock()
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
            self.screen.fill((8, 8, 20))
            self.draw_text_center("Ranking - Top Scores", 36, 60)
            y = 120
            if not rows:
                self.draw_text_center("Nenhum score ainda.", 22, y)
            else:
                header_font = pygame.font.SysFont("Arial", 20)
                col_titles = header_font.render("Pos  Jogador        Pontos   Dif  Data", True, (220,220,220))
                self.screen.blit(col_titles, (40, 100))
                for idx, row in enumerate(rows, start=1):
                    player, score, diff, created = row
                    text = f"{idx:2d}. {player:12.12s}  {score:6d}   {diff:6s}   {created.split('T')[0]}"
                    line = header_font.render(text, True, (200,200,200))
                    self.screen.blit(line, (40, y))
                    y += 28
            self.draw_text_center("Pressione ESC para voltar", 18, HEIGHT-30, (180,180,180))
            pygame.display.flip()
            clock.tick(20)

    def difficulty_menu(self):
        clock = pygame.time.Clock()
        choice = 0
        options = [DIFFICULTY_NORMAL, DIFFICULTY_HARD]
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        choice = max(0, choice - 1)
                    if event.key == pygame.K_DOWN:
                        choice = min(len(options)-1, choice + 1)
                    if event.key == pygame.K_RETURN:
                        self.selected_difficulty = options[choice]
                        return
                    if event.key == pygame.K_ESCAPE:
                        return

            self.screen.fill((6,6,20))
            self.draw_text_center("Selecionar Dificuldade", 36, 120)
            for i, opt in enumerate(options):
                color = (255,255,0) if i == choice else (220,220,220)
                f = pygame.font.SysFont("Arial", 28)
                surf = f.render(opt, True, color)
                rect = surf.get_rect(center=(WIDTH//2, 220 + i*60))
                self.screen.blit(surf, rect)

            self.draw_text_center("Use ↑↓ e Enter. Esc para voltar.", 18, HEIGHT-40, (180,180,180))
            pygame.display.flip()
            clock.tick(30)
    
    def main_menu(self):
        clock = pygame.time.Clock()
        options = ["Iniciar Jogo", "Selecionar Dificuldade", "Ver Ranking", "Sair"]
        idx = 0
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return ("quit",)
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        idx = (idx - 1) % len(options)
                    elif event.key == pygame.K_DOWN:
                        idx = (idx + 1) % len(options)
                    elif event.key == pygame.K_RETURN:
                        choice = options[idx]
                        if choice == "Iniciar Jogo":
                            player = self.input_player_name()
                            if player:
                                return ("start", player, self.selected_difficulty)
                        elif choice == "Selecionar Dificuldade":
                            self.difficulty_menu()
                        elif choice == "Ver Ranking":
                            self.show_ranking()
                        elif choice == "Sair":
                            return ("quit",)
                    elif event.key == pygame.K_ESCAPE:
                        return ("quit",)

            self.screen.fill((5, 10, 30))
            title_font = pygame.font.SysFont("Arial", 48)
            title = title_font.render("Viajante Espacial", True, (255,255,255))
            rect = title.get_rect(center=(WIDTH//2, 80))
            self.screen.blit(title, rect)

            for i, opt in enumerate(options):
                color = (255,255,0) if i == idx else (220,220,220)
                f = pygame.font.SysFont("Arial", 30)
                surf = f.render(opt, True, color)
                r = surf.get_rect(center=(WIDTH//2, 200 + i*60))
                self.screen.blit(surf, r)

            diff_font = pygame.font.SysFont("Arial", 18)
            diff_surf = diff_font.render(f"Dificuldade atual: {self.selected_difficulty}", True, (200,200,200))
            self.screen.blit(diff_surf, (20, HEIGHT-40))

            pygame.display.flip()
            clock.tick(30)
