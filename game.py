import pygame
import random
import sys
import os
import time
from settings import *
from db import save_score
from logger_setup import get_logger

logger = get_logger("game")


def load_image(name):
    """Carrega uma imagem da pasta assets e retorna com alpha."""
    path = os.path.join('assets', name)
    return pygame.image.load(path).convert_alpha()

def load_scaled(name, w, h):
    """Carrega uma imagem e já devolve ela redimensionada."""
    img = load_image(name)
    return pygame.transform.scale(img, (w, h))


# ------------------------------------------------
#                   CLASSES
# ------------------------------------------------

class Player(pygame.sprite.Sprite):
    def __init__(self, all_sprites, bullets):
        super().__init__()
        self.all_sprites = all_sprites
        self.bullets = bullets

        sheet = load_image("sprites_foguete.png")

        largura, altura = sheet.get_size()
        FRAME_W = largura // 2
        FRAME_H = altura // 2

        # normal
        self.frames_normal = [
            sheet.subsurface((0, 0, FRAME_W, FRAME_H)),
            sheet.subsurface((FRAME_W, 0, FRAME_W, FRAME_H)),
        ]

        # tiro
        self.frame_shoot = sheet.subsurface((0, FRAME_H, FRAME_W, FRAME_H))

        # morte
        self.frame_dead = sheet.subsurface((FRAME_W, FRAME_H, FRAME_W, FRAME_H))

        # redimensiona
        self.frames_normal = [
            pygame.transform.scale(f, SIZE_PLAYER)
            for f in self.frames_normal
        ]
        self.frame_shoot = pygame.transform.scale(self.frame_shoot, SIZE_PLAYER)
        self.frame_dead = pygame.transform.scale(self.frame_dead, SIZE_PLAYER)

        self.image = self.frames_normal[0]
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 100))

        self.frame_index = 0
        self.animation_timer = 0
        self.animation_speed = 150

        self.speed = 5
        self.shoot_cooldown = 300
        self.last_shot = 0

        self.dead = False
        self.dead_time = 0

    def update(self):
        if self.dead:
            self.image = self.frame_dead
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += self.speed

        now = pygame.time.get_ticks()
        if now - self.animation_timer > self.animation_speed:
            self.animation_timer = now
            self.frame_index = (self.frame_index + 1) % len(self.frames_normal)
            self.image = self.frames_normal[self.frame_index]

        if keys[pygame.K_SPACE]:
            self.shoot()

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot < self.shoot_cooldown:
            return
        self.last_shot = now

        self.image = self.frame_shoot

        self.all_sprites.game.sound_shoot.play()

        bullet = Bullet(self.rect.centerx, self.rect.top)
        self.all_sprites.add(bullet)
        self.bullets.add(bullet)

    def die(self):
        self.dead = True
        self.dead_time = pygame.time.get_ticks()
        self.image = self.frame_dead


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((6, 20))
        self.image.fill((255, 255, 0))
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = -8

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self, difficulty):
        super().__init__()
        self.image = load_scaled("asteroide.png", *SIZE_ASTEROID)
        self.rect = self.image.get_rect(
            center=(random.randint(40, WIDTH - 40), random.randint(-100, -40))
        )
        if difficulty == DIFFICULTY_NORMAL:
            self.speed = random.randint(3, 5)
        else:
            self.speed = random.randint(5, 7)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()


class Star(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = load_scaled("estrela.png", *SIZE_STAR)
        self.rect = self.image.get_rect(
            center=(random.randint(20, WIDTH - 20), random.randint(-50, -20))
        )
        self.speed = random.randint(1, 3)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()


class MasterStar(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = load_scaled("estrela_master.png", *SIZE_MASTERSTAR)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 3

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()


# ------------------------------------------------
#                   GAME LOOP
# ------------------------------------------------

class Game:
    def __init__(self, screen, player_name, difficulty):
        self.screen = screen
        self.player_name = player_name
        self.difficulty = difficulty

        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.stars = pygame.sprite.Group()
        self.masterstars = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()

        self.all_sprites.game = self
        self.gems_collected = 0
        self.master_stars_collected = 0

        self.sound_star = pygame.mixer.Sound(os.path.join("sounds", "estrela.mp3"))
        self.sound_shoot = pygame.mixer.Sound(os.path.join("sounds", "tiro.mp3"))
        self.sound_explosion = pygame.mixer.Sound(os.path.join("sounds", "explosao.mp3"))

        self.background = load_scaled("background.jpg", WIDTH, HEIGHT)

        self.player = Player(self.all_sprites, self.bullets)
        self.all_sprites.add(self.player)

        self.enemy_timer = 0
        self.star_timer = 0

        if difficulty == "Normal":
            self.enemy_interval = 1200
        elif difficulty == "Dificil":
            self.enemy_interval = 600
        else:
            self.enemy_interval = 900

        self.star_interval = 1800

        self.score = 0
        self.start_time = time.time()

    def spawn_enemy(self):
        e = Enemy(self.difficulty)
        self.all_sprites.add(e)
        self.enemies.add(e)

    def spawn_star(self):
        s = Star()
        self.all_sprites.add(s)
        self.stars.add(s)

    def run(self):
        clock = pygame.time.Clock()

        while True:
            dt = clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            now = pygame.time.get_ticks()

            if now - self.enemy_timer > self.enemy_interval:
                self.enemy_timer = now
                self.spawn_enemy()

            if now - self.star_timer > self.star_interval:
                self.star_timer = now
                self.spawn_star()

            self.all_sprites.update()

            # tiro com inimigo
            hits = pygame.sprite.groupcollide(self.enemies, self.bullets, True, True)
            for enemy in hits:
                drop = MasterStar(enemy.rect.centerx, enemy.rect.centery)
                self.all_sprites.add(drop)
                self.masterstars.add(drop)

            # pega estrela comum
            hits = pygame.sprite.spritecollide(self.player, self.stars, True)
            for _ in hits:
                self.gems_collected += 1
                self.sound_star.play()

            # pega master star
            hits = pygame.sprite.spritecollide(self.player, self.masterstars, True)
            for _ in hits:
                self.master_stars_collected += 1
                self.sound_star.play()

            # colisão player x inimigo
            hits = pygame.sprite.spritecollide(self.player, self.enemies, True)
            if hits:
                self.player.die()
                self.sound_explosion.play()

                try:
                    save_score(self.player_name, int(self.score), self.difficulty)
                except Exception:
                    logger.exception("Erro salvando score ao morrer")

                death_start = pygame.time.get_ticks()
                while pygame.time.get_ticks() - death_start < 700:
                    self.screen.blit(self.background, (0, 0))
                    self.all_sprites.draw(self.screen)
                    pygame.display.flip()

                return

            elapsed = int(time.time() - self.start_time)
            self.score = (
                elapsed * POINTS_PER_SECOND
                + self.gems_collected * POINTS_PER_STAR
                + self.master_stars_collected * POINTS_PER_MASTER_STAR
            )

            self.screen.blit(self.background, (0, 0))
            self.all_sprites.draw(self.screen)

            font = pygame.font.SysFont("Arial", 28)
            score_text = font.render(f"Score: {self.score}", True, (255, 255, 255))
            self.screen.blit(score_text, (10, 10))
            pygame.display.flip()
