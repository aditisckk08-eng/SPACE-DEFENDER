
import pygame
import random
import math
from array import array

# ---------------- INITIALIZATION ----------------

pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

WIDTH = 900
HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SPACE DEFENDER")

clock = pygame.time.Clock()

# ---------------- COLORS ----------------

WHITE = (255, 255, 255)
BLACK = (0, 0, 15)
GREEN = (30, 255, 100)
RED = (255, 60, 70)
YELLOW = (255, 230, 50)
BLUE = (50, 160, 255)
PURPLE = (150, 70, 255)

# ---------------- FONTS ----------------

font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 85)
small_font = pygame.font.Font(None, 28)

# ---------------- SOUND EFFECTS ----------------

def make_sound(frequency, duration):
    if not pygame.mixer.get_init():
        return None

    sample_rate = 44100
    samples = int(sample_rate * duration)
    sound_data = array("h")

    for i in range(samples):
        time = i / sample_rate
        fade = 1 - (i / samples)
        value = int(
            10000 * fade *
            math.sin(2 * math.pi * frequency * time)
        )
        sound_data.append(value)

    return pygame.mixer.Sound(buffer=sound_data.tobytes())


try:
    shoot_sound = make_sound(750, 0.09)
    explosion_sound = make_sound(140, 0.35)
    gameover_sound = make_sound(90, 0.7)
except pygame.error:
    shoot_sound = None
    explosion_sound = None
    gameover_sound = None


def play_sound(sound):
    if sound is not None:
        sound.play()


# ---------------- BACKGROUND ----------------

stars = []

for i in range(100):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(1, 3)
    ])


def draw_background():
    screen.fill(BLACK)

    # Distant planet
    pygame.draw.circle(screen, (30, 25, 85), (730, 130), 75)
    pygame.draw.circle(screen, (65, 45, 130), (730, 130), 60)

    # Stars
    for star in stars:
        pygame.draw.circle(
            screen,
            WHITE,
            (star[0], star[1]),
            star[2]
        )


# ---------------- PLAYER ----------------

player_x = WIDTH // 2
player_y = HEIGHT - 80
player_speed = 6

def draw_player(x, y):
    # Engine flame
    pygame.draw.polygon(
        screen,
        YELLOW,
        [
            (x - 9, y + 15),
            (x, y + 38),
            (x + 9, y + 15)
        ]
    )

    # Spaceship body
    pygame.draw.polygon(
        screen,
        GREEN,
        [
            (x, y - 28),
            (x - 25, y + 20),
            (x, y + 10),
            (x + 25, y + 20)
        ]
    )

    # Cockpit
    pygame.draw.circle(screen, BLUE, (x, y - 3), 8)


# ---------------- ENEMIES ----------------

def create_enemy():
    return {
        "x": random.randint(35, WIDTH - 35),
        "y": random.randint(-500, -50),
        "speed": random.randint(2, 4)
    }


def draw_enemy(enemy):
    x = int(enemy["x"])
    y = int(enemy["y"])

    pygame.draw.ellipse(
        screen,
        RED,
        (x - 25, y - 15, 50, 30)
    )

    pygame.draw.circle(screen, PURPLE, (x - 10, y), 5)
    pygame.draw.circle(screen, PURPLE, (x + 10, y), 5)

    pygame.draw.line(
        screen,
        WHITE,
        (x - 15, y + 10),
        (x + 15, y + 10),
        2
    )


# ---------------- BULLETS ----------------

bullets = []

def draw_bullet(bullet):
    pygame.draw.rect(
        screen,
        YELLOW,
        (bullet["x"] - 3, bullet["y"], 6, 18)
    )


# ---------------- GAME VARIABLES ----------------

def reset_game():
    global player_x, player_y, bullets, enemies
    global score, lives, game_over, last_shot

    player_x = WIDTH // 2
    player_y = HEIGHT - 80

    bullets = []
    enemies = [create_enemy() for i in range(5)]

    score = 0
    lives = 3
    game_over = False
    last_shot = 0


score = 0
lives = 3
game_over = False
last_shot = 0

enemies = []
reset_game()

# ---------------- MAIN GAME LOOP ----------------

running = True

while running:

    dt = clock.tick(60) / 1000

    # EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE and not game_over:
                current_time = pygame.time.get_ticks()

                if current_time - last_shot > 250:
                    bullets.append({
                        "x": player_x,
                        "y": player_y - 25
                    })

                    last_shot = current_time
                    play_sound(shoot_sound)

            if event.key == pygame.K_r and game_over:
                reset_game()

    keys = pygame.key.get_pressed()

    # PLAYER MOVEMENT
    if not game_over:

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player_y -= player_speed

        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player_y += player_speed

        player_x = max(25, min(WIDTH - 25, player_x))
        player_y = max(35, min(HEIGHT - 35, player_y))

    # BACKGROUND
    draw_background()

    # PLAYER
    draw_player(player_x, player_y)

    # PLAYER RECTANGLE FOR COLLISION
    player_rect = pygame.Rect(
        player_x - 20,
        player_y - 20,
        40,
        40
    )

    # ENEMY MOVEMENT AND COLLISION
    if not game_over:

        for enemy in enemies:

            enemy["y"] += enemy["speed"]

            enemy_rect = pygame.Rect(
                int(enemy["x"]) - 23,
                int(enemy["y"]) - 13,
                46,
                26
            )

            if player_rect.colliderect(enemy_rect):

                lives -= 1
                play_sound(explosion_sound)
                enemy.update(create_enemy())

                if lives <= 0:
                    game_over = True
                    play_sound(gameover_sound)

            elif enemy["y"] > HEIGHT:

                lives -= 1
                enemy.update(create_enemy())

                if lives <= 0:
                    game_over = True
                    play_sound(gameover_sound)

            draw_enemy(enemy)

    else:
        for enemy in enemies:
            draw_enemy(enemy)

    # BULLET MOVEMENT
    if not game_over:

        for bullet in bullets[:]:

            bullet["y"] -= 9

            bullet_rect = pygame.Rect(
                bullet["x"] - 3,
                bullet["y"],
                6,
                18
            )

            draw_bullet(bullet)

            if bullet["y"] < 0:
                bullets.remove(bullet)
                continue

            # BULLET-ENEMY COLLISION
            for enemy in enemies:

                enemy_rect = pygame.Rect(
                    int(enemy["x"]) - 23,
                    int(enemy["y"]) - 13,
                    46,
                    26
                )

                if bullet_rect.colliderect(enemy_rect):

                    if bullet in bullets:
                        bullets.remove(bullet)

                    score += 10
                    play_sound(explosion_sound)
                    enemy.update(create_enemy())
                    break

    # SCORE AND LIVES
    score_text = font.render(
        "SCORE: " + str(score),
        True,
        WHITE
    )

    lives_text = font.render(
        "LIVES: " + str(lives),
        True,
        GREEN
    )

    screen.blit(score_text, (20, 20))
    screen.blit(lives_text, (WIDTH - 150, 20))

    # GAME OVER SCREEN
    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(190)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        game_over_text = big_font.render(
            "GAME OVER",
            True,
            RED
        )

        final_score = font.render(
            "Final Score: " + str(score),
            True,
            WHITE
        )

        restart_text = font.render(
            "Press R to Restart",
            True,
            YELLOW
        )

        quit_text = small_font.render(
            "Close the window to exit",
            True,
            WHITE
        )

        screen.blit(
            game_over_text,
            game_over_text.get_rect(center=(WIDTH // 2, 250))
        )

        screen.blit(
            final_score,
            final_score.get_rect(center=(WIDTH // 2, 330))
        )

        screen.blit(
            restart_text,
            restart_text.get_rect(center=(WIDTH // 2, 390))
        )

        screen.blit(
            quit_text,
            quit_text.get_rect(center=(WIDTH // 2, 440))
        )

    pygame.display.flip()

pygame.quit()
