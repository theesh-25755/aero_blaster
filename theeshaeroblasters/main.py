import random
import pygame
from objects import Background, Player, Enemy, Bullet, Explosion, Fuel, \
                    Powerup, Button, Message, BlinkingText

pygame.init()
SCREEN = WIDTH, HEIGHT = 500, 750

info = pygame.display.Info()
width = info.current_w
height = info.current_h

if width >= height:
    win = pygame.display.set_mode(SCREEN, pygame.NOFRAME)
else:
    win = pygame.display.set_mode(SCREEN, pygame.NOFRAME | pygame.SCALED | pygame.FULLSCREEN)

clock = pygame.time.Clock()
FPS = 60

# COLORS **********************************************************************
WHITE = (255, 255, 255)
BLUE = (30, 144,255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 20)
GRAY = (100, 100, 100)
LIGHT_BLUE = (173, 216, 230)  # For progress bar background

# IMAGES **********************************************************************
plane_img = pygame.image.load('Assets/plane.png')
logo_img = pygame.image.load('Assets/logo.png')
clouds_img = pygame.image.load('Assets/clouds.png')
clouds_img = pygame.transform.scale(clouds_img, (500,250))

home_img = pygame.image.load('Assets/Buttons/homeBtn.png')
replay_img = pygame.image.load('Assets/Buttons/replay.png')
sound_off_img = pygame.image.load("Assets/Buttons/soundOffBtn.png")
sound_on_img = pygame.image.load("Assets/Buttons/soundOnBtn.png")

# Create close and minimize buttons with proper size and visuals
close_img = pygame.Surface((20, 20), pygame.SRCALPHA)
pygame.draw.line(close_img, RED, (0, 0), (20, 20), 2)
pygame.draw.line(close_img, RED, (20, 0), (0, 20), 2)

minimize_img = pygame.Surface((20, 20), pygame.SRCALPHA)
pygame.draw.line(minimize_img, GREEN, (0, 10), (20, 10), 2)

# BUTTONS *********************************************************************
home_btn = Button(home_img, (24, 24), WIDTH // 4 - 18, HEIGHT//2 + 120)
replay_btn = Button(replay_img, (36,36), WIDTH // 2  - 18, HEIGHT//2 + 115)
sound_btn = Button(sound_on_img, (24, 24), WIDTH - WIDTH // 4 - 18, HEIGHT//2 + 120)
close_btn = Button(close_img, (20, 20), WIDTH - 30, 10)
minimize_btn = Button(minimize_img, (20, 20), WIDTH - 60, 10)

# FONTS ***********************************************************************
game_over_font = 'Fonts/ghostclan.ttf'
tap_to_play_font = 'Fonts/BubblegumSans-Regular.ttf'
score_font = 'Fonts/DalelandsUncialBold-82zA.ttf'
final_score_font = 'Fonts/DroneflyRegular-K78LA.ttf'

# Adjusted score position to avoid overlap with window controls
game_over_msg = Message(WIDTH//2, 400, 30, 'Game Over', game_over_font, WHITE, win)
score_msg = Message(WIDTH-50, 60, 30, '0', final_score_font, RED, win)
final_score_msg = Message(WIDTH//2, 350, 30, '0', final_score_font, RED, win)
tap_to_play_msg = tap_to_play = BlinkingText(WIDTH//2, HEIGHT-60, 35, "Tap To Play",
                 tap_to_play_font, WHITE, win)

# SOUNDS **********************************************************************
player_bullet_fx = pygame.mixer.Sound('Sounds/gunshot.wav')
click_fx = pygame.mixer.Sound('Sounds/click.mp3')
collision_fx = pygame.mixer.Sound('Sounds/mini_exp.mp3')
blast_fx = pygame.mixer.Sound('Sounds/blast.wav')
fuel_fx = pygame.mixer.Sound('Sounds/fuel.wav')

pygame.mixer.music.load('Sounds/Defrini - Spookie.mp3')
pygame.mixer.music.play(loops=-1)
pygame.mixer.music.set_volume(0.1)

# GROUPS & OBJECTS ************************************************************
bg = Background(win)
p = Player(144, HEIGHT - 100)

enemy_group = pygame.sprite.Group()
player_bullet_group = pygame.sprite.Group()
enemy_bullet_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()
fuel_group = pygame.sprite.Group()
powerup_group = pygame.sprite.Group()

# FUNCTIONS *******************************************************************
def shoot_bullet():
    x, y = p.rect.center[0], p.rect.y

    if p.powerup > 0:
        for dx in range(-3, 4):
            b = Bullet(x, y, 4, dx)
            player_bullet_group.add(b)
        p.powerup -= 1
    else:
        b = Bullet(x-30, y, 6)
        player_bullet_group.add(b)
        b = Bullet(x+30, y, 6)
        player_bullet_group.add(b)
    player_bullet_fx.play()

def reset():
    enemy_group.empty()
    player_bullet_group.empty()
    enemy_bullet_group.empty()
    explosion_group.empty()
    fuel_group.empty()
    powerup_group.empty()
    p.reset(p.x, p.y)

def draw_window_controls():
    # Draw close and minimize buttons with background
    pygame.draw.rect(win, (40, 40, 40), (WIDTH-70, 5, 65, 30), border_radius=15)
    close_btn.draw(win)
    minimize_btn.draw(win)
    
    # Add hover effects
    mouse_pos = pygame.mouse.get_pos()
    if close_btn.rect.collidepoint(mouse_pos):
        pygame.draw.circle(win, (100, 0, 0), close_btn.rect.center, 12)
        close_btn.draw(win)
    if minimize_btn.rect.collidepoint(mouse_pos):
        pygame.draw.circle(win, (0, 100, 0), minimize_btn.rect.center, 12)
        minimize_btn.draw(win)

def draw_progress_bar(win, progress):
    """Draw a loading progress bar"""
    bar_width = 300
    bar_height = 20
    x = WIDTH // 2 - bar_width // 2
    y = HEIGHT - 100  # Position above the "Tap To Play" message
    
    # Draw background
    pygame.draw.rect(win, LIGHT_BLUE, (x, y, bar_width, bar_height), border_radius=10)
    # Draw progress
    pygame.draw.rect(win, BLUE, (x, y, bar_width * progress, bar_height), border_radius=10)
    # Draw outline
    pygame.draw.rect(win, WHITE, (x, y, bar_width, bar_height), 2, border_radius=10)

# VARIABLES *******************************************************************
level = 1
plane_destroy_count = 0
plane_frequency = 5000
start_time = pygame.time.get_ticks()

moving_left = False
moving_right = False

home_page = True
game_page = False
score_page = False

score = 0
sound_on = True
loading_progress = 0  # Progress from 0 to 1
loading_complete = False

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                running = False

        if event.type == pygame.KEYDOWN and game_page:
            if event.key == pygame.K_LEFT:
                moving_left = True
            if event.key == pygame.K_RIGHT:
                moving_right = True
            if event.key == pygame.K_SPACE:
                shoot_bullet()

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            
            # Check window controls first
            if close_btn.rect.collidepoint(pos):
                running = False
                click_fx.play()
                continue
            elif minimize_btn.rect.collidepoint(pos):
                pygame.display.iconify()
                click_fx.play()
                continue
                
            if home_page and loading_complete:  # Only allow tap to play when loading is complete
                home_page = False
                game_page = True
                click_fx.play()
            elif game_page:
                x, y = event.pos
                if p.rect.collidepoint((x,y)):
                    shoot_bullet()
                elif x <= WIDTH // 2:
                    moving_left = True
                elif x > WIDTH // 2:
                    moving_right = True
            elif score_page:
                if home_btn.rect.collidepoint(pos):
                    home_page = True
                    game_page = False
                    score_page = False
                    reset()
                    click_fx.play()
                    plane_destroy_count = 0
                    level = 1
                    score = 0
                elif replay_btn.rect.collidepoint(pos):
                    score_page = False
                    game_page = True
                    reset()
                    click_fx.play()
                    plane_destroy_count = 0
                    score = 0
                elif sound_btn.rect.collidepoint(pos):
                    sound_on = not sound_on
                    if sound_on:
                        sound_btn.update_image(sound_on_img)
                        pygame.mixer.music.play(loops=-1)
                    else:
                        sound_btn.update_image(sound_off_img)
                        pygame.mixer.music.stop()

        if event.type == pygame.KEYUP:
            moving_left = False
            moving_right = False

        if event.type == pygame.MOUSEBUTTONUP:
            moving_left = False
            moving_right = False

    # Update loading progress (simulated)
    if home_page and not loading_complete:
        loading_progress += 0.01  # Adjust this value to control loading speed
        if loading_progress >= 1:
            loading_progress = 1
            loading_complete = True

    # Draw the appropriate screen
    if home_page:
        win.fill(BLACK)
        
        # Center the logo
        logo_rect = logo_img.get_rect(center=(WIDTH//2, HEIGHT//3))
        win.blit(logo_img, logo_rect)
        
        # Draw loading progress bar
        draw_progress_bar(win, loading_progress)
        
        # Only show "Tap To Play" when loading is complete
        if loading_complete:
            tap_to_play_msg.update()
        
        draw_window_controls()

    elif score_page:
        win.fill(BLACK)
        win.blit(logo_img, (30, 50))
        game_over_msg.update()
        final_score_msg.update(score)

        if home_btn.draw(win):
            home_page = True
            game_page = False
            score_page = False
            reset()
            click_fx.play()
            plane_destroy_count = 0
            level = 1
            score = 0
            loading_progress = 0  # Reset loading for next time
            loading_complete = False

        if replay_btn.draw(win):
            score_page = False
            game_page = True
            reset()
            click_fx.play()
            plane_destroy_count = 0
            score = 0

        if sound_btn.draw(win):
            sound_on = not sound_on
            if sound_on:
                sound_btn.update_image(sound_on_img)
                pygame.mixer.music.play(loops=-1)
            else:
                sound_btn.update_image(sound_off_img)
                pygame.mixer.music.stop()
        
        draw_window_controls()

    elif game_page:
        current_time = pygame.time.get_ticks()
        delta_time = current_time - start_time
        if delta_time >= plane_frequency:
            if level == 1:
                type = 1
            elif level == 2:
                type = 2
            elif level == 3:
                type = 3
            elif level == 4:
                type = random.randint(4, 5)
            elif level == 5:
                type = random.randint(1, 5)

            x = random.randint(10, WIDTH - 100)
            e = Enemy(x, -150, type)
            enemy_group.add(e)
            start_time = current_time

        if plane_destroy_count:
            if plane_destroy_count % 5 == 0 and level < 5:
                level += 1
                plane_destroy_count = 0

        p.fuel -= 0.05
        bg.update(1)
        win.blit(clouds_img, (0, 70))

        p.update(moving_left, moving_right, explosion_group)
        p.draw(win)

        player_bullet_group.update()
        player_bullet_group.draw(win)
        enemy_bullet_group.update()
        enemy_bullet_group.draw(win)
        explosion_group.update()
        explosion_group.draw(win)
        fuel_group.update()
        fuel_group.draw(win)
        powerup_group.update()
        powerup_group.draw(win)

        enemy_group.update(enemy_bullet_group, explosion_group)
        enemy_group.draw(win)

        if p.alive:
            player_hit = pygame.sprite.spritecollide(p, enemy_bullet_group, False)
            for bullet in player_hit:
                p.health -= bullet.damage
                
                x, y = bullet.rect.center
                explosion = Explosion(x, y, 1)
                explosion_group.add(explosion)
                bullet.kill()
                collision_fx.play()

            for bullet in player_bullet_group:
                planes_hit = pygame.sprite.spritecollide(bullet, enemy_group, False)
                for plane in planes_hit:
                    plane.health -= bullet.damage
                    if plane.health <= 0:
                        x, y = plane.rect.center
                        rand = random.random()
                        if rand >= 0.9:
                            power = Powerup(x, y)
                            powerup_group.add(power)
                        elif rand >= 0.3:
                            fuel = Fuel(x, y)
                            fuel_group.add(fuel)

                        plane_destroy_count += 1
                        blast_fx.play()

                    x, y = bullet.rect.center
                    explosion = Explosion(x, y, 1)
                    explosion_group.add(explosion)
                    bullet.kill()
                    collision_fx.play()

            player_collide = pygame.sprite.spritecollide(p, enemy_group, True)
            if player_collide:
                x, y = p.rect.center
                explosion = Explosion(x, y, 2)
                explosion_group.add(explosion)

                x, y = player_collide[0].rect.center
                explosion = Explosion(x, y, 2)
                explosion_group.add(explosion)
                p.health = 0
                p.alive = False

            if pygame.sprite.spritecollide(p, fuel_group, True):
                p.fuel += 25
                if p.fuel >= 100:
                    p.fuel = 100
                fuel_fx.play()

            if pygame.sprite.spritecollide(p, powerup_group, True):
                p.powerup += 2
                fuel_fx.play()

        if not p.alive or p.fuel <= -10:
            if len(explosion_group) == 0:
                game_page = False
                score_page = True
                reset()

        score += 1
        score_msg.update(score)

        fuel_color = RED if p.fuel <= 40 else GREEN
        pygame.draw.rect(win, fuel_color, (30, 20, p.fuel, 10), border_radius=4)
        pygame.draw.rect(win, WHITE, (30, 20, 100, 10), 2, border_radius=4)
        pygame.draw.rect(win, BLUE, (30, 32, p.health, 10), border_radius=4)
        pygame.draw.rect(win, WHITE, (30, 32, 100, 10), 2, border_radius=4)
        win.blit(plane_img, (10, 15))
        
        draw_window_controls()

    pygame.draw.rect(win, WHITE, (0,0, WIDTH, HEIGHT), 5, border_radius=4)
    clock.tick(FPS)
    pygame.display.update()

pygame.quit()