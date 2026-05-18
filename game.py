import pygame
import sys
import random
import os

# 1. Initialize Pygame Setup
pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Spacebar Clicker - Clean Rocket Edition")

# COLORS
BLACK = (10, 10, 20)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
CYAN = (0, 255, 255)

# FONT ENGINE
font = pygame.font.SysFont("Arial", 30)
large_font = pygame.font.SysFont("Arial", 60)

# GAME STATES
score = 0
game_over = False

# Stars Background
stars = []
for i in range(50):
    stars.append([random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)])

# --- 🖼️ IMAGE LOADING & ULTIMATE BACKGROUND REMOVER ---
player_img = None
enemy_img = None

# 1. Player Rocket Load (img/spaceship2.jpg)
player_path = os.path.join("img", "spaceship2.jpg")
if os.path.exists(player_path):
    # Dynamic alpha mode injection
    raw_img = pygame.image.load(player_path).convert_alpha()
    
    # 🔥 ADVANCED CODE TRICK: Grid Pattern Vansh Engine
    # Chobir top-left corner-er (0,0) pixel color-ta autometic track kora hocche background color hishebe
    bg_color = raw_img.get_at((0, 0))
    raw_img.set_colorkey(bg_color)
    
    # 2nd layer checker pattern force bypass (Jodi ekhono grid box ektu thake)
    # Eita chobir frame key threshold set kore shada system transform korbe
    player_surface = pygame.Surface(raw_img.get_size(), pygame.SRCALPHA)
    for x in range(raw_img.get_width()):
        for y in range(raw_img.get_height()):
            r, g, b, a = raw_img.get_at((x, y))
            # Jodi pixel ta shada ba gray chouko grid color range-e pore, ota vanish hobe
            if r > 180 and g > 180 and b > 180:
                player_surface.set_at((x, y), (0, 0, 0, 0))
            else:
                player_surface.set_at((x, y), (r, g, b, a))
                
    player_img = pygame.transform.scale(player_surface, (60, 60))
else:
    print(f"[ALERT] '{player_path}' folder-e paoa jayni!")

# 2. Enemy UFO Load (img/spaceship3.jpg)
enemy_path = os.path.join("img", "spaceship3.jpg")
if os.path.exists(enemy_path):
    enemy_img = pygame.image.load(enemy_path).convert()
    enemy_img.set_colorkey((255, 255, 255)) 
    enemy_img = pygame.transform.scale(enemy_img, (60, 60))

# --- 🎵 MUSIC LOADER (audio.mp3 FIXED) ---
if os.path.exists("audio.mp3"):
    try:
        pygame.mixer.music.load("audio.mp3")
        pygame.mixer.music.play(-1)
    except Exception as e:
        pass

# PLAYER PROPERTIES
player_width = 60
player_height = 60
player_x = (SCREEN_WIDTH // 2) - (player_width // 2)
player_y = 500
player_speed = 9

# BULLET PROPERTIES
bullets = []
bullet_speed = 14
shoot_cooldown = 0

# ENEMY PROPERTIES
enemies = []
enemy_width = 60
enemy_height = 60
enemy_speed = 4
enemy_spawn_timer = 0

clock = pygame.time.Clock()
running = True

# --- Main Game Loop ---
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                enemies.clear()
                bullets.clear()
                score = 0
                player_x = (SCREEN_WIDTH // 2) - (player_width // 2)
                game_over = False

    if not game_over:
        if shoot_cooldown > 0:
            shoot_cooldown -= 1
            
        enemy_spawn_timer += 1
        if enemy_spawn_timer > 25:
            ex = random.randint(0, SCREEN_WIDTH - enemy_width)
            ey = -60
            enemies.append([ex, ey])
            enemy_spawn_timer = 0

        keys = pygame.key.get_pressed()
        if keys[keys[pygame.K_LEFT] or keys[pygame.K_LEFT]]: pass # Standard syntax safety
        if keys[pygame.K_LEFT]:  player_x -= player_speed
        if keys[pygame.K_RIGHT]: player_x += player_speed

        if keys[pygame.K_SPACE] and shoot_cooldown == 0:
            bullet_x = player_x + (player_width // 2) - 2
            bullet_y = player_y
            bullets.append([bullet_x, bullet_y])
            shoot_cooldown = 8

        if player_x < 0: player_x = 0
        if player_x > SCREEN_WIDTH - player_width: player_x = SCREEN_WIDTH - player_width

        for bullet in bullets[:]:
            bullet[1] -= bullet_speed
            if bullet[1] < 0: bullets.remove(bullet)

        player_rect = pygame.Rect(player_x, player_y, player_width, player_height)
        for enemy in enemies[:]:
            enemy[1] += enemy_speed
            enemy_rect = pygame.Rect(enemy[0], enemy[1], enemy_width, enemy_height)
            if enemy_rect.colliderect(player_rect) or enemy[1] > SCREEN_HEIGHT:
                game_over = True

        for bullet in bullets[:]:
            bullet_rect = pygame.Rect(bullet[0], bullet[1], 4, 15)
            for enemy in enemies[:]:
                enemy_rect = pygame.Rect(enemy[0], enemy[1], enemy_width, enemy_height)
                if bullet_rect.colliderect(enemy_rect):
                    if bullet in bullets: bullets.remove(bullet)
                    if enemy in enemies: enemies.remove(enemy)
                    score += 10
                    break

    # --- RENDERING SYSTEM DRAW SECTION ---
    screen.fill(BLACK)
    
    # Background Stars
    for star in stars:
        pygame.draw.circle(screen, (150, 150, 150), (star[0], star[1]), 1)
        
    # Bullets Draw
    for bullet in bullets:
        pygame.draw.rect(screen, YELLOW, (bullet[0], bullet[1], 4, 15))
        
    # Enemies Render
    for enemy in enemies:
        if enemy_img:
            screen.blit(enemy_img, (enemy[0], enemy[1]))
        else:
            pygame.draw.rect(screen, RED, (enemy[0], enemy[1], enemy_width, enemy_height))
    
    # Player Rocket Render (Forced Grid Vanish Output)
    if player_img:
        screen.blit(player_img, (player_x, player_y))
    else:
        pygame.draw.rect(screen, CYAN, (player_x, player_y, player_width, player_height))
    
    # Score Board Draw
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (20, 20))
    
    if game_over:
        over_text = large_font.render("GAME OVER", True, RED)
        restart_text = font.render("Press 'R' to Restart Game", True, CYAN)
        screen.blit(over_text, (SCREEN_WIDTH // 2 - 160, SCREEN_HEIGHT // 2 - 50))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 + 30))
    
    pygame.display.flip()

pygame.quit()
sys.exit()