import pygame
import random
import json
import os

pygame.init()

# Screen settings
WIDTH = 400
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Mon")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)

# Game settings
bird_x = 100
bird_y = 300
bird_velocity = 0
GRAVITY = 0.5
JUMP = -10
pipe_width = 50
pipe_gap = 150
pipe_speed = 3

# Fonts
font = pygame.font.Font(None, 36)
title_font = pygame.font.Font(None, 48)

# Game states
MENU = 0
TUTORIAL = 1
PLAYING = 2
GAME_OVER = 3
LEADERBOARD = 4
game_state = MENU

# Leaderboard
LEADERBOARD_FILE = "leaderboard.json"

def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, 'r') as f:
            return json.load(f)
    return []

def save_leaderboard(scores):
    with open(LEADERBOARD_FILE, 'w') as f:
        json.dump(scores, f)

def update_leaderboard(new_score):
    scores = load_leaderboard()
    scores.append(new_score)
    scores.sort(reverse=True)
    scores = scores[:5]  # Keep top 5 only
    save_leaderboard(scores)

def reset_game():
    global bird_y, bird_velocity, pipe_x, pipe_height, score
    bird_y = 300
    bird_velocity = 0
    pipe_x = WIDTH
    pipe_height = random.randint(100, 400)
    score = 0

def draw_menu():
    screen.fill(WHITE)
    title = title_font.render("Flappy Mon", True, BLACK)
    start_text = font.render("Press SPACE to start", True, BLACK)
    tutorial_text = font.render("Press T for tutorial", True, BLACK)
    leaderboard_text = font.render("Press L for leaderboard", True, BLACK)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 150))
    screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, 300))
    screen.blit(tutorial_text, (WIDTH//2 - tutorial_text.get_width()//2, 350))
    screen.blit(leaderboard_text, (WIDTH//2 - leaderboard_text.get_width()//2, 400))

def draw_tutorial():
    screen.fill(WHITE)
    title = title_font.render("Tutorial", True, BLACK)
    line1 = font.render("Use SPACE to jump", True, BLACK)
    line2 = font.render("Avoid the pipes", True, BLACK)
    line3 = font.render("Press SPACE to play", True, BLACK)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 150))
    screen.blit(line1, (WIDTH//2 - line1.get_width()//2, 250))
    screen.blit(line2, (WIDTH//2 - line2.get_width()//2, 300))
    screen.blit(line3, (WIDTH//2 - line3.get_width()//2, 400))

def draw_leaderboard():
    screen.fill(WHITE)
    title = title_font.render("Leaderboard", True, BLACK)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
    
    scores = load_leaderboard()
    for i, s in enumerate(scores[:5]):
        score_text = font.render(f"{i+1}. {s}", True, BLACK)
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 200 + i*50))
    
    back_text = font.render("Press M for menu", True, BLACK)
    screen.blit(back_text, (WIDTH//2 - back_text.get_width()//2, 450))

def draw_game_over():
    screen.fill(WHITE)
    game_over_text = title_font.render("Game Over", True, BLACK)
    score_text = font.render(f"Score: {score}", True, BLACK)
    restart_text = font.render("Press R to restart", True, BLACK)
    menu_text = font.render("Press M for menu", True, BLACK)
    screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, 150))
    screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 250))
    screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, 300))
    screen.blit(menu_text, (WIDTH//2 - menu_text.get_width()//2, 350))

# Main loop
clock = pygame.time.Clock()
running = True
score = 0
pipe_x = WIDTH
pipe_height = random.randint(100, 400)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if game_state == MENU:
                if event.key == pygame.K_SPACE:
                    game_state = PLAYING
                elif event.key == pygame.K_t:
                    game_state = TUTORIAL
                elif event.key == pygame.K_l:
                    game_state = LEADERBOARD
            elif game_state == TUTORIAL:
                if event.key == pygame.K_SPACE:
                    game_state = PLAYING
            elif game_state == PLAYING:
                if event.key == pygame.K_SPACE:
                    bird_velocity = JUMP
            elif game_state == GAME_OVER:
                if event.key == pygame.K_r:
                    reset_game()
                    game_state = PLAYING
                elif event.key == pygame.K_m:
                    reset_game()
                    game_state = MENU
            elif game_state == LEADERBOARD:
                if event.key == pygame.K_m:
                    game_state = MENU
                elif event.key == pygame.K_r:
                    reset_game()
                    game_state = PLAYING

    if game_state == MENU:
        draw_menu()

    elif game_state == TUTORIAL:
        draw_tutorial()

    elif game_state == PLAYING:
        # Bird physics
        bird_velocity += GRAVITY
        bird_y += bird_velocity

        # Pipe movement
        pipe_x -= pipe_speed

        # Generate new pipes
        if pipe_x < -pipe_width:
            pipe_x = WIDTH
            pipe_height = random.randint(100, 400)
            score += 1

        # Collisions
        bird_rect = pygame.Rect(bird_x, bird_y, 30, 30)
        pipe_top = pygame.Rect(pipe_x, 0, pipe_width, pipe_height)
        pipe_bottom = pygame.Rect(pipe_x, pipe_height + pipe_gap, pipe_width, HEIGHT)

        if (bird_rect.colliderect(pipe_top) or 
            bird_rect.colliderect(pipe_bottom) or 
            bird_y > HEIGHT or bird_y < 0):
            update_leaderboard(score)
            game_state = LEADERBOARD  # Changed from GAME_OVER to LEADERBOARD

        # Game drawing
        screen.fill(WHITE)
        pygame.draw.rect(screen, GREEN, (pipe_x, 0, pipe_width, pipe_height))
        pygame.draw.rect(screen, GREEN, (pipe_x, pipe_height + pipe_gap, pipe_width, HEIGHT))
        pygame.draw.rect(screen, BLACK, (bird_x, bird_y, 30, 30))
        score_text = font.render(f"Score: {score}", True, BLACK)
        screen.blit(score_text, (10, 10))

    elif game_state == GAME_OVER:
        draw_game_over()

    elif game_state == LEADERBOARD:
        draw_leaderboard()

    pygame.display.update()
    clock.tick(60)

pygame.quit()