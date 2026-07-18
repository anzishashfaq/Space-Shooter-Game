"""
SPACE SHOOTER - Pygame Edition
Run: python 2_space_shooter.py
Controls: Arrow Keys / A-D to move, SPACE to shoot, R to restart, ESC to quit
"""

import pygame
import random
import sys
import math

pygame.init()

WIDTH, HEIGHT = 700, 800
FPS = 60

# ---------- Colors (Deep space neon theme) ----------
SPACE_TOP = (5, 5, 20)
SPACE_BOTTOM = (20, 5, 40)
PLAYER_COLOR = (0, 255, 220)
PLAYER_GLOW = (0, 200, 255)
BULLET_COLOR = (255, 240, 100)
ENEMY_COLORS = [(255, 70, 100), (255, 130, 60), (200, 70, 255)]
EXPLOSION_COLORS = [(255, 200, 0), (255, 100, 0), (255, 50, 0)]
TEXT_COLOR = (230, 230, 255)
HUD_ACCENT = (120, 200, 255)
STAR_COLOR = (255, 255, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")
clock = pygame.time.Clock()

font_big = pygame.font.SysFont("consolas", 50, bold=True)
font_med = pygame.font.SysFont("consolas", 26, bold=True)
font_small = pygame.font.SysFont("consolas", 18)


def draw_vertical_gradient(surface, top_color, bottom_color):
    for i in range(HEIGHT):
        ratio = i / HEIGHT
        r = top_color[0] + (bottom_color[0] - top_color[0]) * ratio
        g = top_color[1] + (bottom_color[1] - top_color[1]) * ratio
        b = top_color[2] + (bottom_color[2] - top_color[2]) * ratio
        pygame.draw.line(surface, (int(r), int(g), int(b)), (0, i), (WIDTH, i))


class Star:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(0.5, 3)
        self.size = random.choice([1, 1, 1, 2])

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randint(0, WIDTH)

    def draw(self, surf):
        alpha = min(255, int(self.speed * 90))
        pygame.draw.circle(surf, STAR_COLOR, (int(self.x), int(self.y)), self.size)


class Player:
    def __init__(self):
        self.w, self.h = 46, 46
        self.x = WIDTH // 2
        self.y = HEIGHT - 90
        self.speed = 7
        self.cooldown = 0
        self.health = 100
        self.lives = 3

    def rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
        self.x = max(self.w // 2, min(WIDTH - self.w // 2, self.x))
        self.y = max(HEIGHT // 2, min(HEIGHT - self.h // 2, self.y))
        if self.cooldown > 0:
            self.cooldown -= 1

    def draw(self, surf):
        glow = pygame.Surface((self.w + 30, self.h + 30), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*PLAYER_GLOW, 60), (glow.get_width() // 2, glow.get_height() // 2), self.w // 2 + 10)
        surf.blit(glow, (self.x - glow.get_width() // 2, self.y - glow.get_height() // 2))

        # ship as a triangle/polygon
        points = [
            (self.x, self.y - self.h // 2),
            (self.x - self.w // 2, self.y + self.h // 2),
            (self.x, self.y + self.h // 4),
            (self.x + self.w // 2, self.y + self.h // 2),
        ]
        pygame.draw.polygon(surf, PLAYER_COLOR, points)
        pygame.draw.polygon(surf, (255, 255, 255), points, 2)
        # engine flame
        flame_h = random.randint(8, 18)
        pygame.draw.polygon(surf, (255, 180, 60), [
            (self.x - 8, self.y + self.h // 4),
            (self.x + 8, self.y + self.h // 4),
            (self.x, self.y + self.h // 4 + flame_h),
        ])

    def shoot(self, bullets):
        if self.cooldown == 0:
            bullets.append(Bullet(self.x, self.y - self.h // 2))
            bullets.append(Bullet(self.x - 16, self.y - self.h // 3))
            bullets.append(Bullet(self.x + 16, self.y - self.h // 3))
            self.cooldown = 10


class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 11
        self.r = 4

    def update(self):
        self.y -= self.speed

    def offscreen(self):
        return self.y < -10

    def rect(self):
        return pygame.Rect(self.x - self.r, self.y - self.r, self.r * 2, self.r * 2)

    def draw(self, surf):
        glow = pygame.Surface((16, 16), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*BULLET_COLOR, 100), (8, 8), 8)
        surf.blit(glow, (self.x - 8, self.y - 8))
        pygame.draw.circle(surf, BULLET_COLOR, (int(self.x), int(self.y)), self.r)


class Enemy:
    def __init__(self, level):
        self.w, self.h = 40, 34
        self.x = random.randint(self.w, WIDTH - self.w)
        self.y = -40
        self.speed = random.uniform(1.5, 2.5) + level * 0.15
        self.color = random.choice(ENEMY_COLORS)
        self.hp = 1 if random.random() > 0.15 else 2
        self.drift = random.uniform(-1, 1)
        self.t = random.uniform(0, 10)

    def update(self):
        self.y += self.speed
        self.t += 0.05
        self.x += math.sin(self.t) * 1.2

    def offscreen(self):
        return self.y > HEIGHT + 40

    def rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

    def draw(self, surf):
        points = [
            (self.x, self.y + self.h // 2),
            (self.x - self.w // 2, self.y - self.h // 2),
            (self.x, self.y - self.h // 4),
            (self.x + self.w // 2, self.y - self.h // 2),
        ]
        pygame.draw.polygon(surf, self.color, points)
        pygame.draw.polygon(surf, (255, 255, 255), points, 1)


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-4, 4)
        self.life = random.randint(15, 30)
        self.color = color
        self.r = random.randint(2, 4)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surf):
        if self.life > 0:
            alpha_surf = pygame.Surface((self.r * 2, self.r * 2), pygame.SRCALPHA)
            pygame.draw.circle(alpha_surf, (*self.color, max(0, min(255, self.life * 10))), (self.r, self.r), self.r)
            surf.blit(alpha_surf, (self.x - self.r, self.y - self.r))


def spawn_explosion(particles, x, y):
    for _ in range(18):
        particles.append(Particle(x, y, random.choice(EXPLOSION_COLORS)))


def draw_hud(score, level, player):
    pygame.draw.rect(screen, (10, 10, 25), (0, 0, WIDTH, 60))
    pygame.draw.line(screen, HUD_ACCENT, (0, 60), (WIDTH, 60), 2)
    score_text = font_med.render(f"Score: {score}", True, TEXT_COLOR)
    level_text = font_small.render(f"Level {level}", True, HUD_ACCENT)
    lives_text = font_small.render(f"Lives: {'❤ ' * player.lives}", True, (255, 80, 100))
    screen.blit(score_text, (16, 14))
    screen.blit(level_text, (16, 42))
    screen.blit(lives_text, (WIDTH - lives_text.get_width() - 16, 14))

    # health bar
    bar_w, bar_h = 160, 12
    bx, by = WIDTH - bar_w - 16, 38
    pygame.draw.rect(screen, (60, 20, 20), (bx, by, bar_w, bar_h), border_radius=4)
    hp_w = int(bar_w * max(0, player.health) / 100)
    color = (0, 220, 100) if player.health > 50 else (255, 180, 0) if player.health > 20 else (255, 40, 40)
    pygame.draw.rect(screen, color, (bx, by, hp_w, bar_h), border_radius=4)


def game_over_screen(score, high_score):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))
    over = font_big.render("GAME OVER", True, (255, 60, 60))
    s = font_med.render(f"Score: {score}   Best: {high_score}", True, TEXT_COLOR)
    r = font_small.render("Press R to Restart or ESC to Quit", True, (200, 200, 200))
    screen.blit(over, (WIDTH // 2 - over.get_width() // 2, HEIGHT // 2 - 80))
    screen.blit(s, (WIDTH // 2 - s.get_width() // 2, HEIGHT // 2))
    screen.blit(r, (WIDTH // 2 - r.get_width() // 2, HEIGHT // 2 + 50))


def main():
    stars = [Star() for _ in range(120)]
    player = Player()
    bullets = []
    enemies = []
    particles = []
    score = 0
    high_score = 0
    level = 1
    spawn_timer = 0
    running = True
    game_over = False

    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if game_over and event.key == pygame.K_r:
                    player = Player()
                    bullets, enemies, particles = [], [], []
                    score = 0
                    level = 1
                    spawn_timer = 0
                    game_over = False

        keys = pygame.key.get_pressed()

        if not game_over:
            player.update(keys)
            if keys[pygame.K_SPACE]:
                player.shoot(bullets)

            spawn_timer += 1
            spawn_rate = max(15, 45 - level * 2)
            if spawn_timer >= spawn_rate:
                spawn_timer = 0
                enemies.append(Enemy(level))

            for b in bullets[:]:
                b.update()
                if b.offscreen():
                    bullets.remove(b)

            for e in enemies[:]:
                e.update()
                if e.offscreen():
                    enemies.remove(e)
                    player.health -= 8
                    if player.health <= 0:
                        player.lives -= 1
                        player.health = 100
                        if player.lives <= 0:
                            game_over = True
                            high_score = max(high_score, score)

            # collisions bullets-enemies
            for b in bullets[:]:
                for e in enemies[:]:
                    if b.rect().colliderect(e.rect()):
                        e.hp -= 1
                        if b in bullets:
                            bullets.remove(b)
                        if e.hp <= 0:
                            spawn_explosion(particles, e.x, e.y)
                            if e in enemies:
                                enemies.remove(e)
                            score += 15
                            if score // 200 + 1 > level:
                                level += 1
                        break

            # collisions player-enemies
            for e in enemies[:]:
                if e.rect().colliderect(player.rect()):
                    spawn_explosion(particles, e.x, e.y)
                    enemies.remove(e)
                    player.health -= 30
                    if player.health <= 0:
                        player.lives -= 1
                        player.health = 100
                        if player.lives <= 0:
                            game_over = True
                            high_score = max(high_score, score)

            for p in particles[:]:
                p.update()
                if p.life <= 0:
                    particles.remove(p)

        # ---------- Draw ----------
        draw_vertical_gradient(screen, SPACE_TOP, SPACE_BOTTOM)
        for s in stars:
            s.update()
            s.draw(screen)

        for e in enemies:
            e.draw(screen)
        for b in bullets:
            b.draw(screen)
        for p in particles:
            p.draw(screen)
        if not game_over:
            player.draw(screen)

        draw_hud(score, level, player)

        if game_over:
            game_over_screen(score, max(high_score, score))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
