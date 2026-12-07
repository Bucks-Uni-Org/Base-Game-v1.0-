import pygame
from pygame.locals import *
import random
from barrier import create_barriers # Import create_barriers function from barrier.py
from menu import draw_main_menu, draw_end_screen 

pygame.init()

pygame.joystick.init()
joystick = None
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    print("Controller connected:", joystick.get_name())
else:
    print("No controller found")

clock = pygame.time.Clock()
fps = 60

screen_width = 600
screen_height = 800
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Space Invaders')

font40 = pygame.font.SysFont('Impact', 40)

shoot_sound = pygame.mixer.Sound("shoot.wav")
shoot_sound.set_volume(0.5)

muted = False
game_state = "menu"

def toggle_mute():
    global muted
    muted = not muted
    shoot_sound.set_volume(0 if muted else 0.5)

rows = 3
cols = 5
alien_cooldown = 1500 #increased by 500 to make it fair since more bullets 
last_alien_shot = pygame.time.get_ticks()
countdown = 3
last_count = pygame.time.get_ticks()
game_over = 0

boss_active = False
boss_health_start = 10
boss_health = boss_health_start
boss_last_shot = pygame.time.get_ticks()
boss_cooldown = 700

red = (255, 0, 0)
green = (0, 255, 0)
white = (255, 255, 255)
blue = (0, 0, 255)
yellow = (255, 255, 0)
black = (0, 0, 0)

player_img = pygame.image.load('player.png').convert_alpha()
alien1_img = pygame.image.load('red.png').convert_alpha() # red alien
alien2_img = pygame.image.load('green.png').convert_alpha() # green alien
alien3_img = pygame.image.load('yellow.png').convert_alpha() # yellow alien
life_img = pygame.image.load('heart.png').convert_alpha()

player_img = pygame.transform.scale(player_img, (50, 30))
alien1_img = pygame.transform.scale(alien1_img, (40, 25))
alien1_img = pygame.transform.rotate(alien1_img, 180)
alien2_img = pygame.transform.scale(alien2_img, (40, 25))
alien3_img = pygame.transform.scale(alien3_img, (40, 25))
boss_img = pygame.transform.scale(alien1_img, (120, 40))
life_img = pygame.transform.scale(life_img, (30, 18))

def draw_text(text, x, y):
    img = font40.render(text, True, white)
    screen.blit(img, (x, y))

def draw_lives(lives):
    for i in range(lives):
        screen.blit(life_img, (screen_width - 40 - (i * 35), 10))

class Spaceship(pygame.sprite.Sprite):
    def __init__(self, x, y, lives):
        super().__init__()
        self.image = player_img
        self.rect = self.image.get_rect(center=(x, y))
        self.start_pos = (x, y)
        self.lives = lives
        self.last_shot = pygame.time.get_ticks()
        self.invincible_until = 0

    def is_invincible(self):
        return pygame.time.get_ticks() < self.invincible_until

    def respawn(self):
        self.rect.center = self.start_pos
        self.invincible_until = pygame.time.get_ticks() + 2000 

    def update(self):
        speed = 8
        cooldown = 400
        result = 0

        key = pygame.key.get_pressed()
        if (key[K_a] or key[K_LEFT]) and self.rect.left > 0:
            self.rect.x -= speed
        if (key[K_d] or key[K_RIGHT]) and self.rect.right < screen_width:
            self.rect.x += speed

        time_now = pygame.time.get_ticks()
        if key[K_SPACE] and time_now - self.last_shot > cooldown:
            bullet = Bullet(self.rect.centerx, self.rect.top)
            bullet_group.add(bullet)
            shoot_sound.play()
            self.last_shot = time_now

        global joystick
        if joystick is not None:
            axis_x = joystick.get_axis(0)  # left/right
            deadzone = 0.2

            if axis_x < -deadzone and self.rect.left > 0:
                self.rect.x -= speed
            if axis_x > deadzone and self.rect.right < screen_width:
                self.rect.x += speed

            shoot_button = joystick.get_button(0)
            time_now2 = pygame.time.get_ticks()
            if shoot_button and time_now2 - self.last_shot > cooldown:
                bullet = Bullet(self.rect.centerx, self.rect.top)
                bullet_group.add(bullet)
                shoot_sound.play()
                self.last_shot = time_now2

        if self.lives <= 0:
            self.kill()
            result = -1

        return result

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((4, 12))
        self.image.fill(yellow)
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        global boss_health
        self.rect.y -= 6

        if self.rect.bottom < 0:
            self.kill()
            return

        if pygame.sprite.spritecollide(self, alien_group, True):
            self.kill()

        if boss_active:
            if pygame.sprite.spritecollide(self, boss_group, False):
                self.kill()
                boss_health -= 1

class Alien(pygame.sprite.Sprite):
    direction = 1  #The wave of aliens move in sync
    speed = 1 #Starting speed value that will increase
    
    def __init__(self, x, y, alien_type):
        super().__init__()
        self.alien_type = alien_type
#Organising the layers of each Alien type
        if alien_type == 0:
            self.image = alien1_img
        elif alien_type == 1:
            self.image = alien2_img
        elif alien_type == 2:
            self.image = alien3_img
            
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        self.rect.x += Alien.direction * Alien.speed #Fixing old/outdated update funciton for alien class. 

class AlienBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed_y=3, speed_x=0):  #adding speed_x for speeding up
        super().__init__()
        self.image = pygame.Surface((4, 12))
        self.image.fill(white)
        self.rect = self.image.get_rect(center=(x, y))

        self.speed_y = speed_y   #
        self.speed_x = speed_x

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x

        if self.rect.top > screen_height:
            self.kill()
            return

        if pygame.sprite.spritecollide(self, spaceship_group, False):
            self.kill()
            if not spaceship.is_invincible():
                spaceship.lives -= 1
                spaceship.respawn()

class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = boss_img
        self.rect = self.image.get_rect(center=(x, y))
        self.move_dir = 3

    def update(self):
        self.rect.x += self.move_dir
        if self.rect.left <= 0 or self.rect.right >= screen_width:
            self.move_dir *= -1

spaceship_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
alien_group = pygame.sprite.Group()
alien_bullet_group = pygame.sprite.Group()
boss_group = pygame.sprite.Group()

def create_aliens():
    for row in range(rows): 
        for col in range(cols):
            alien_type = (rows - 1) - row #Adding row for each type of alien
            alien = Alien(120 + col * 90, 80 + row * 60, alien_type)
            alien_group.add(alien)

create_aliens()

green_barriers = create_barriers(screen_width, screen_height) # Variable storing returned sprite group, height and width passed into function

spaceship = Spaceship(screen_width // 2, screen_height - 100, 3)
spaceship_group.add(spaceship)

def reset_game():
    global countdown, last_count, game_over, boss_active, boss_health, boss_last_shot, last_alien_shot, green_barriers
    countdown = 3
    last_count = pygame.time.get_ticks()
    game_over = 0
    boss_active = False
    boss_health = boss_health_start
    boss_last_shot = pygame.time.get_ticks()
    last_alien_shot = pygame.time.get_ticks()

    bullet_group.empty()
    alien_bullet_group.empty()
    alien_group.empty()
    boss_group.empty()

    Alien.direction = 1
    Alien.speed = 1
    create_aliens()
    green_barriers = create_barriers(screen_width, screen_height)

    spaceship.lives = 3
    spaceship.rect.center = spaceship.start_pos
    spaceship.invincible_until = 0
    spaceship_group.add(spaceship)

if __name__ == "__main__":
    run = True
    while run:
        clock.tick(fps)
        screen.fill(black)

        events = pygame.event.get()
        for event in events:
            if event.type == QUIT:
                run = False
            if event.type == KEYDOWN and event.key == K_m:
                toggle_mute()

        # MAIN MENU
        if game_state == "menu":
            buttons = draw_main_menu(screen, muted, [alien1_img, alien2_img, alien3_img])
            for event in events:
                if buttons["play"].clicked(event) or (event.type == KEYDOWN and event.key == K_RETURN):
                    reset_game()
                    game_state = "playing"
                elif buttons["mute"].clicked(event):
                    toggle_mute()
                elif buttons["quit"].clicked(event):
                    run = False
            pygame.display.update()
            continue

        if countdown == 0:
            time_now = pygame.time.get_ticks()

            if not boss_active:
                if time_now - last_alien_shot > alien_cooldown and len(alien_group) > 0:
                    #one random alien shoots, its bullet pattern depends on its colour
                    shooter = random.choice(alien_group.sprites())
                    x, y = shooter.rect.centerx, shooter.rect.bottom
                    if shooter.alien_type == 0:    #red: single bullet
                        alien_bullet_group.add(AlienBullet(x, y))
                    elif shooter.alien_type == 1:  #green: double bullet - shotgun spread
                        for dx in (-1.5, 1.5):
                            alien_bullet_group.add(AlienBullet(x, y, speed_x=dx))
                    else:                          #yellow: 4 bullet - shotgun spread
                        for dx in (-2.5, -0.8, 0.8, 2.5):
                            alien_bullet_group.add(AlienBullet(x, y, speed_x=dx))

                    last_alien_shot = time_now

                if len(alien_group) == 0 and game_over == 0:
                    boss = Boss(screen_width // 2, 120)
                    boss_group.add(boss)
                    boss_active = True
                    boss_health = boss_health_start

            if boss_active and len(boss_group) > 0 and game_over == 0:
                if time_now - boss_last_shot > boss_cooldown:
                    boss_sprite = boss_group.sprites()[0]
                    bullet = AlienBullet(boss_sprite.rect.centerx, boss_sprite.rect.bottom, speed_y=5)
                    alien_bullet_group.add(bullet)
                    boss_last_shot = time_now

            if game_over == 0:
                game_over = spaceship.update()
                bullet_group.update()

                #alien speed increase mechanic as aliens die
                total_aliens = rows * cols
                aliens_alive = len(alien_group)
                if aliens_alive > 0:
                    Alien.speed = 1 + ((total_aliens - aliens_alive) / total_aliens * 2)

                #Making the alien wave bounce horizontally
                for alien in alien_group.sprites():
                    #if right or left edge
                    if alien.rect.right >= screen_width or alien.rect.left <= 0:
                        Alien.direction *= -1 #flipping direction for all aliens
                        for a in alien_group.sprites():
                            if a.rect.right > screen_width:
                                a.rect.right = screen_width
                            if a.rect.left < 0:
                                a.rect.left = 0
                        break

                alien_group.update()
                alien_bullet_group.update()
                boss_group.update()

                if boss_active and boss_health <= 0:
                    boss_group.empty()
                    game_over = 1

        else:
            draw_text("GET READY!", screen_width // 2 - 120, screen_height // 2)
            draw_text(str(countdown), screen_width // 2 - 10, screen_height // 2 + 60)

            if pygame.time.get_ticks() - last_count > 1000:
                countdown -= 1
                last_count = pygame.time.get_ticks()

        spaceship_group.draw(screen)
        if spaceship.is_invincible():
            pygame.draw.circle(screen, (0,200,255), spaceship.rect.center, 35, 2)
        bullet_group.draw(screen)
        alien_group.draw(screen)
        alien_bullet_group.draw(screen)
        boss_group.draw(screen)
        draw_lives(spaceship.lives)

        for barrier in green_barriers: # for every barrier object in the green_barriers sprite group
            barrier_hit = pygame.sprite.spritecollide(barrier, bullet_group, True) # Hold the list of player bullets touching barrier, True deletes them
            alien_barrier_hit = pygame.sprite.spritecollide(barrier, alien_bullet_group, True) # Hold the list of alien bullets touching barrier
            if barrier_hit: # if the list is not empty, at least one bullet hit
                barrier.hit() # Then the hit() method from the Barrier class is called on the barrier
            if alien_barrier_hit: # if the list is not empty, at least one bullet hit
                barrier.hit() # Then the hit() method from the Barrier class is called on the barrier
            barrier.draw(screen) # barrier is drawn on screen

        if boss_active and len(boss_group) > 0:
            draw_text(f"Boss HP: {boss_health}", 10, 10)

        if countdown == 0 and game_over != 0:
            buttons = draw_end_screen(screen, game_over == 1, muted) 
            for event in events:
                if buttons["restart"].clicked(event) or (event.type == KEYDOWN and event.key == K_RETURN):
                    reset_game()
                elif buttons["mute"].clicked(event):
                    toggle_mute()
                elif buttons["quit"].clicked(event):
                    run = False 

        pygame.display.update()

    pygame.quit()