import pygame
import sys
import random
import os
import math

# 1. Initialize Pygame Setup
pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Galactic Evolution: Overdrive")

# COLORS
BLACK = (5, 5, 15)
YELLOW = (255, 220, 0)     # গোল্ডেন ভাইব
WHITE = (255, 255, 255)
RED = (255, 50, 50)
CYAN = (0, 255, 255)
ORANGE = (255, 120, 0)
GREEN = (0, 255, 100)
PURPLE = (160, 32, 240)
BLUE = (30, 144, 255)

# FONT ENGINE
font = pygame.font.SysFont("Arial", 24, bold=True)
large_font = pygame.font.SysFont("Arial", 50, bold=True)
sub_font = pygame.font.SysFont("Arial", 20)

# GAME STATES
score = 0
current_level = 1
player_lives = 3
game_started = False  
game_over = False
level_cleared = False         # লেভেল স্টপ ও অভিনন্দন দেখানোর স্টেট
level_clear_timer = 0         # টাইমার ট্র্যাকিং এর জন্য

particles = []

# DYNAMIC MUSIC SYSTEM TRACKER
current_track = ""

def play_level_music(level):
    global current_track
    track_to_play = "audio_level1.mp3" if level == 1 else "audio_level2.mp3"
    
    if not os.path.exists(track_to_play) and os.path.exists("audio.mp3"):
        track_to_play = "audio.mp3"

    if current_track != track_to_play and os.path.exists(track_to_play):
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(track_to_play)
            pygame.mixer.music.play(-1)
            current_track = track_to_play
        except:
            pass

# প্রথম লেভেলের মিউজিক লোড
play_level_music(1)

# SPECIAL ITEMS
bombs = []          
missile_items = []  
stars = [[random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT), random.randint(1, 4)] for _ in range(60)]

# --- 🖼️ IMAGE LOADING & BG REMOVER ---
player_raw = None
enemy_raw = None

player_path = os.path.join("img", "spaceship2.jpg")
if os.path.exists(player_path):
    img = pygame.image.load(player_path).convert_alpha()
    bg_color = img.get_at((0, 0))
    img.set_colorkey(bg_color)
    player_surface = pygame.Surface(img.get_size(), pygame.SRCALPHA)
    for x in range(img.get_width()):
        for y in range(img.get_height()):
            r, g, b, a = img.get_at((x, y))
            if r > 180 and g > 180 and b > 180:
                player_surface.set_at((x, y), (0, 0, 0, 0))
            else:
                player_surface.set_at((x, y), (r, g, b, a))
    player_raw = pygame.transform.scale(player_surface, (60, 60))

enemy_path = os.path.join("img", "spaceship3.jpg")
if os.path.exists(enemy_path):
    enemy_raw = pygame.image.load(enemy_path).convert()
    enemy_raw.set_colorkey((255, 255, 255)) 
    enemy_raw = pygame.transform.scale(enemy_raw, (60, 60))

# CONFIG
player_width, player_height = 60, 60
player_x = (SCREEN_WIDTH // 2) - (player_width // 2)
player_y = 500
player_speed = 10

enemy_width = 60
enemy_height = 60

bullets = []       
enemy_bullets = [] 
enemies = []       
shoot_cooldown = 0
enemy_spawn_timer = 0
hazard_timer = 0
bullet_speed = 16
enemy_bullet_speed = 9 # বুলেট স্পিড একটু বাড়ানো হয়েছে (কঠিন করার জন্য)

def create_explosion(x, y, colors=[YELLOW, ORANGE, RED], count=20):
    for _ in range(count):
        particles.append([x + 30, y + 30, random.uniform(-5, 5), random.uniform(-5, 5), random.randint(10, 25), random.choice(colors)])

clock = pygame.time.Clock()
running = True

# --- Main Game Loop ---
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if not game_started and event.key == pygame.K_SPACE:
                game_started = True
                
            if game_over and event.key == pygame.K_r:
                enemies.clear()
                bullets.clear()
                enemy_bullets.clear()
                particles.clear()
                bombs.clear()
                missile_items.clear()
                score = 0
                current_level = 1
                player_lives = 3
                player_x = (SCREEN_WIDTH // 2) - (player_width // 2)
                play_level_music(1)
                game_over = False
                level_cleared = False

    # ব্যাকগ্রাউন্ডের তারা মুভমেন্ট (লেভেল ক্লিয়ার হলে থামবে)
    if not level_cleared:
        for star in stars:
            star[1] += star[2] * (0.3 + (current_level * 0.05))
            if star[1] > SCREEN_HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, SCREEN_WIDTH)

    if game_started and not game_over:
        
        # 📈 LEVEL UP MECHANISM (১০০ স্কোরে লেভেল ২-এ যাবে যাতে ক্রস করতে টাইম লাগে)
        target_score = 100
        if score >= target_score and current_level == 1 and not level_cleared:
            level_cleared = True
            level_clear_timer = pygame.time.get_ticks() # এখানে ফিক্স করা হয়েছে (pygame.time.get_ticks())
            
            # 🔊 লেভেল আপ সাউন্ড প্লে
            if os.path.exists("level_up_voice.wav"):
                try:
                    voice = pygame.mixer.Sound("level_up_voice.wav")
                    voice.play()
                except:
                    pass
        
        # লেভেল ক্লিয়ার স্ক্রিন হ্যান্ডলিং (৫ সেকেন্ড বিরতি)
        if level_cleared:
            current_time = pygame.time.get_ticks() # এখানেও ফিক্স করা হয়েছে
            if current_time - level_clear_timer > 5000: # ৫০০০ মিলি-সেকেন্ড = ৫ সেকেন্ড
                current_level = 2
                level_cleared = False
                # স্ক্রিন ক্লিয়ার করে লেভেল ২ এর জন্য রেডি করা
                enemies.clear()
                bullets.clear()
                enemy_bullets.clear()
                bombs.clear()
                play_level_music(2)
        
        # যদি লেভেল ক্লিয়ার অবস্থায় না থাকে তবেই গেমের লজিক চলবে
        if not level_cleared:
            # 👿 গেমপ্লে কঠিন করার ব্যালেন্সিং ম্যাট্রিক্স
            base_enemy_speed = 5 + (current_level * 0.5) # স্পিড বাড়ানো হয়েছে
            spawn_rate = max(12, 35 - int(current_level * 5)) # এনিমি দ্রুত স্পন হবে

            if shoot_cooldown > 0: shoot_cooldown -= 1
                
            # ENEMY SPAWNER
            enemy_spawn_timer += 1
            if enemy_spawn_timer > spawn_rate:
                ex = random.randint(0, SCREEN_WIDTH - enemy_width)
                types_pool = ["normal"]
                if current_level >= 2: 
                    types_pool.append("zigzag")
                    types_pool.append("fast") # লেভেল ২ এ ফাস্ট এনিমিও আসবে
                
                chosen_type = random.choice(types_pool)
                enemies.append([ex, -60, chosen_type, ex, random.uniform(0, 50)])
                enemy_spawn_timer = 0

            # HAZARDS
            hazard_timer += 1
            if hazard_timer > 150: # দ্রুত বোম্ব পড়বে
                if random.random() < 0.6: 
                    bombs.append([random.randint(40, SCREEN_WIDTH - 40), -40, random.randint(5, 9)])
                if random.random() < 0.2: 
                    missile_items.append([random.randint(40, SCREEN_WIDTH - 40), -40])
                hazard_timer = 0

            # Movement
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:  player_x -= player_speed
            if keys[pygame.K_RIGHT]: player_x += player_speed

            # SHOOT MECHANISM
            if keys[pygame.K_SPACE] and shoot_cooldown == 0:
                if current_level == 1:
                    bullets.append([player_x + (player_width // 2), player_y, "normal", 0])
                    shoot_cooldown = 12 # কুলডাউন সামান্য বাড়ানো হয়েছে যাতে প্লেয়ারকে মেপে শুট করতে হয়
                elif current_level == 2:
                    bullets.append([player_x + 6, player_y + 10, "twin_laser", 0])
                    bullets.append([player_x + player_width - 12, player_y + 10, "twin_laser", 0])
                    shoot_cooldown = 10
                else:
                    bullets.append([player_x + (player_width // 2) - 4, player_y, "heavy_missile", 0])
                    bullets.append([player_x - 4, player_y + 15, "heavy_missile", -2]) 
                    bullets.append([player_x + player_width, player_y + 15, "heavy_missile", 2])  
                    shoot_cooldown = 8

            if player_x < 0: player_x = 0
            if player_x > SCREEN_WIDTH - player_width: player_x = SCREEN_WIDTH - player_width

            # Update Bullets
            for bullet in bullets[:]:
                bullet[1] -= bullet_speed if bullet[2] != "heavy_missile" else (bullet_speed + 2)
                bullet[0] += bullet[3] 
                if bullet[1] < 0 or bullet[0] < 0 or bullet[0] > SCREEN_WIDTH:
                    bullets.remove(bullet)

            # Update Bombs
            p_rect = pygame.Rect(player_x, player_y, player_width, player_height)
            for bomb in bombs[:]:
                bomb[1] += bomb[2]
                if pygame.Rect(bomb[0], bomb[1], 24, 24).colliderect(p_rect):
                    player_lives -= 1
                    create_explosion(bomb[0]-15, bomb[1]-15, [RED, ORANGE], 35)
                    bombs.remove(bomb)
                    if player_lives <= 0: game_over = True
                elif bomb[1] > SCREEN_HEIGHT:
                    create_explosion(bomb[0]-15, SCREEN_HEIGHT - 50, [ORANGE, YELLOW], 15) 
                    bombs.remove(bomb)

            # Update Missile Collectibles
            for m_item in missile_items[:]:
                m_item[1] += 3
                if pygame.Rect(m_item[0], m_item[1], 25, 25).colliderect(p_rect):
                    for enemy in enemies:
                        create_explosion(enemy[0], enemy[1], [CYAN, WHITE], 15)
                        score += 10
                    enemies.clear()
                    missile_items.remove(m_item)
                elif m_item[1] > SCREEN_HEIGHT:
                    missile_items.remove(m_item)

            # Update Enemy Bullets
            for e_bullet in enemy_bullets[:]:
                e_bullet[1] += enemy_bullet_speed
                if e_bullet[1] > SCREEN_HEIGHT:
                    enemy_bullets.remove(e_bullet)
                elif pygame.Rect(e_bullet[0], e_bullet[1], 6, 12).colliderect(p_rect):
                    enemy_bullets.remove(e_bullet)
                    player_lives -= 1
                    create_explosion(player_x, player_y, [RED, WHITE])
                    if player_lives <= 0: game_over = True

            # Enemy Core Loop
            for enemy in enemies[:]:
                enemy[4] += 0.1
                enemy[1] += base_enemy_speed + 5 if enemy[2] == "fast" else base_enemy_speed
                
                # জিজ-জ্যাগ মুভমেন্ট রেঞ্জ বাড়ানো হয়েছে
                if enemy[2] == "zigzag":
                    enemy[0] = enemy[3] + math.sin(enemy[1] * 0.05) * 75

                # লেভেল ২ এ এনিমিরা অনেক ঘন ঘন ফায়ার করবে
                fire_chance = 40 if current_level >= 2 else 80
                if random.randint(1, fire_chance) == 5:
                    enemy_bullets.append([enemy[0] + 28, enemy[1] + 50])

                enemy_rect = pygame.Rect(enemy[0], enemy[1], enemy_width, enemy_height)
                if enemy_rect.colliderect(p_rect) or enemy[1] > SCREEN_HEIGHT:
                    create_explosion(enemy[0], enemy[1])
                    if enemy_rect.colliderect(p_rect):
                        player_lives -= 1
                        if player_lives <= 0: game_over = True
                    enemies.remove(enemy)

            # Bullet Collisions
            for bullet in bullets[:]:
                b_w, b_h = (14, 20) if bullet[2] == "normal" else ((6, 18) if bullet[2] == "twin_laser" else (10, 22))
                b_rect = pygame.Rect(bullet[0] - b_w//2, bullet[1], b_w, b_h)
                for enemy in enemies[:]:
                    if b_rect.colliderect(pygame.Rect(enemy[0], enemy[1], enemy_width, enemy_height)):
                        create_explosion(enemy[0], enemy[1], [CYAN, BLUE, WHITE] if current_level >= 2 else [YELLOW, ORANGE])
                        if bullet in bullets: bullets.remove(bullet)
                        enemies.remove(enemy)
                        score += 20 if enemy[2] != "normal" else 10
                        break

        # Particles Engine
        for p in particles[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 1
            if p[4] <= 0: particles.remove(p)

    # --- RENDERING SECTION ---
    screen.fill(BLACK)
    for star in stars: pygame.draw.circle(screen, (150, 150, 160), (int(star[0]), int(star[1])), 1)
    for p in particles: pygame.draw.circle(screen, p[5], (int(p[0]), int(p[1])), max(1, int(p[4] * 0.15)))
        
    if not game_started:
        title_text = large_font.render("GALACTIC EVOLUTION", True, CYAN)
        start_text = font.render("PRESS SPACE TO START", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60))
        screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
        
    else:
        # লেভেল ক্লিয়ার বা অভিনন্দন স্ক্রিন ড্রয়িং
        if level_cleared:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 10, 30, 200)) 
            screen.blit(overlay, (0,0))
            
            congrats_text = large_font.render("CONGRATULATIONS!", True, YELLOW)
            info_text = font.render("Level 1 Cleared Successfully!", True, GREEN)
            next_text = sub_font.render("Get ready... Level 2 is starting in 5 seconds...", True, WHITE)
            
            screen.blit(congrats_text, (SCREEN_WIDTH // 2 - congrats_text.get_width() // 2, SCREEN_HEIGHT // 2 - 80))
            screen.blit(info_text, (SCREEN_WIDTH // 2 - info_text.get_width() // 2, SCREEN_HEIGHT // 2))
            screen.blit(next_text, (SCREEN_WIDTH // 2 - next_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))
            
        else:
            # নরমাল গেম অবজেক্ট ড্রয়িং
            for bomb in bombs:
                pygame.draw.circle(screen, RED, (bomb[0]+12, bomb[1]+12), 12)
                pygame.draw.circle(screen, ORANGE, (bomb[0]+12, bomb[1]+12), 6)

            for m_item in missile_items:
                pygame.draw.polygon(screen, BLUE, [(m_item[0]+12, m_item[1]), (m_item[0], m_item[1]+24), (m_item[0]+24, m_item[1]+24)])
                pygame.draw.rect(screen, CYAN, (m_item[0]+9, m_item[1]+10, 6, 10))

            for bullet in bullets:
                if bullet[2] == "normal":
                    bx, by = bullet[0], bullet[1]
                    pygame.draw.polygon(screen, YELLOW, [(bx, by), (bx - 6, by + 12), (bx, by + 22), (bx + 6, by + 12)]) 
                    pygame.draw.polygon(screen, WHITE, [(bx, by + 4), (bx - 3, by + 12), (bx, by + 18), (bx + 3, by + 12)]) 
                    pygame.draw.line(screen, ORANGE, (bx - 8, by + 10), (bx + 8, by + 10), 2) 
                elif bullet[2] == "twin_laser":
                    pygame.draw.rect(screen, CYAN, (bullet[0], bullet[1], 6, 18))
                elif bullet[2] == "heavy_missile":
                    pygame.draw.rect(screen, BLUE, (bullet[0], bullet[1], 8, 22)) 
                    pygame.draw.rect(screen, ORANGE, (bullet[0]+2, bullet[1]+18, 4, 6)) 

            for e_bullet in enemy_bullets: pygame.draw.rect(screen, RED, (e_bullet[0], e_bullet[1], 6, 12))
                
            for enemy in enemies:
                if enemy_raw:
                    screen.blit(enemy_raw, (enemy[0], enemy[1]))
                    if current_level >= 2: pygame.draw.rect(screen, RED, (enemy[0], enemy[1], enemy_width, enemy_height), 1)
                else:
                    pygame.draw.rect(screen, RED, (enemy[0], enemy[1], enemy_width, enemy_height))
            
            if player_raw:
                screen.blit(player_raw, (player_x, player_y))
                if current_level == 2:
                    pygame.draw.circle(screen, CYAN, (player_x + 30, player_y + 30), 42, 1) 
            else:
                pygame.draw.rect(screen, CYAN, (player_x, player_y, player_width, player_height))
                
        # UI HUD
        screen.blit(font.render(f"Score: {score}", True, WHITE), (20, 20))
        lvl_color = GREEN if current_level == 1 else BLUE
        screen.blit(font.render(f"Level: {current_level}/100", True, lvl_color), (20, 55))
        
        for i in range(player_lives): pygame.draw.rect(screen, RED, (SCREEN_WIDTH - 35 - (i * 28), 25, 18, 18))
        screen.blit(font.render("Lives:", True, WHITE), (SCREEN_WIDTH - 120, 20))
        
        if game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180)) 
            screen.blit(overlay, (0,0))
            over_text = large_font.render("MISSION FAILED", True, RED)
            restart_text = sub_font.render("PRESS 'R' TO RESTART", True, CYAN)
            screen.blit(over_text, (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 25))
    
    pygame.display.flip()

pygame.quit()
sys.exit()