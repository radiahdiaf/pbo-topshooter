import sys
import pygame 
from sys import exit
import math
import random
pygame.init()
#setting
width = 1280
height = 720
fps = 60

character_spawn_x = 400
character_spawn_y = 500
white = (0, 255, 100)
kecepatan = 0.7
player_hp = 5

peluru_speed = 5
cooldown_peluru = 50
lama_peluru = 100
damage_peluru = 0.5

kecepatan_musuh = 0.3
hp_musuh = 3
damage_musuh = 1

wave = 1
max_musuh = 5
spawn_delay = 2000
wave_cleared = False
last_spawn_time = pygame.time.get_ticks()

screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("game pbo")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)


white = (255, 255, 255)
blue = (0, 0, 255)
red = (255, 0, 0)

start_time = pygame.time.get_ticks()

def spawn_enemy():
    global enemies
    x = random.randint(0, width)
    y = random.choice([0, height - 40])  
    enemies.add(musuh(x, y))

class character(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.hp = player_hp
        self.iframe = 0
        self.iframe_duration = 1000
        self.pos = pygame.Vector2(character_spawn_x, character_spawn_y)
        self.radius = 25
        self.hitbox = pygame.Rect(self.pos.x - 25, self.pos.y - 25, 50, 50)
        self.color = red
        self.kecepatannya = kecepatan
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.color, (25, 25), 25)
        self.rect = self.image.get_rect(center=(self.pos.x, self.pos.y))
        self.tembak = False
        self.tembakan_cooldown = 500

    def draw(self, surface):
        surface.blit(self.rotated_image, self.rotated_rect)
        pygame.draw.rect(surface, (0, 0, 0), self.hitbox, 2)
        
    def batasan(self, width, height):
        if self.pos.x - 25 < 0:
            self.pos.x = 25
        if self.pos.x + 25 > width:
            self.pos.x = width - 25
        if self.pos.y - 25 < 0:
            self.pos.y = 25
        if self.pos.y + 25 > height:
            self.pos.y = height - 25
    def user_input(self, keys):
        self.velocity_x = 0
        self.velocity_y = 0

        if keys[pygame.K_w]:
            self.velocity_y = -self.kecepatannya
        if keys[pygame.K_s]:
            self.velocity_y = self.kecepatannya
        if keys[pygame.K_a]:
            self.velocity_x = -self.kecepatannya
        if keys[pygame.K_d]:
            self.velocity_x = self.kecepatannya
        if self.velocity_x != 0 and self.velocity_y != 0:
            self.velocity_x *= math.sqrt(0.5)
            self.velocity_y *= math.sqrt(0.5)
        if pygame.mouse.get_pressed()[0]:
            self.tembak = True
            self.menembak()
        else:
            self.tembak = False
    def menembak(self):
     if self.tembakan_cooldown <= 0:
        bullet = peluru(self.pos.x, self.pos.y, self.angle)
        bullets.add(bullet)
        self.tembakan_cooldown = cooldown_peluru

    def totasi(self):
        mouse_pos = pygame.mouse.get_pos()
        dx = mouse_pos[0] - self.pos.x
        dy = mouse_pos[1] - self.pos.y

        self.angle = math.degrees(math.atan2(dy, dx))
        self.rotated_image = pygame.transform.rotate(self.image, -self.angle)
        self.rotated_rect = self.rotated_image.get_rect(center=self.pos)
        
    def gerak(self):
        self.pos += pygame.Vector2(self.velocity_x, self.velocity_y)
        self.hitbox.center = self.pos
    def update(self, keys, width, height):
        self.user_input(keys)
        self.gerak()
        self.rect.center = self.pos
        self.batasan(width, height)
        self.totasi()
        if self.tembakan_cooldown > 0:
            self.tembakan_cooldown -= 1
class peluru(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()
        self.pos = pygame.Vector2(x, y)
        self.radius = 5
        self.color = (0, 0, 0)
        self.speed = peluru_speed
        self.damage = damage_peluru
        self.angle = angle
        self.x_vel = math.cos(self.angle * (2*math.pi / 360)) * self.speed
        self.y_vel = math.sin(self.angle * (2*math.pi / 360)) * self.speed
        self.image = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.color, (5, 5), 5)
        self.rect = self.image.get_rect(center=(self.pos.x, self.pos.y))
        self.lifetime = lama_peluru
        self.spawn_time = pygame.time.get_ticks()

    def peluru_move(self):
        self.pos.x += self.x_vel
        self.pos.y += self.y_vel
        self.rect.center = self.pos
        
        
    def update(self):
        rad_angle = math.radians(self.angle)
        self.pos.x += math.cos(rad_angle) * self.speed
        self.pos.y += math.sin(rad_angle) * self.speed
        self.rect.center = self.pos
        if pygame.time.get_ticks() - self.spawn_time > self.lifetime:
            self.kill()
    def draw(self, surface):
        surface.blit(self.image, self.rect)

class musuh(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.pos = pygame.Vector2(x, y)
        self.speed = kecepatan_musuh
        self.hp = hp_musuh
        self.damage = damage_musuh

        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.circle(self.image, blue, (20,20), 20)
        self.rect = self.image.get_rect(center=self.pos)

    def update(self, player_pos):
        self.rect.center = self.pos
        direction = player_pos - self.pos
        if direction.length() != 0:
            direction = direction.normalize()
        self.pos += direction * self.speed
        self.rect.center = self.pos


character = character()
bullets = pygame.sprite.Group()
enemies = pygame.sprite.Group()

for i in range(5):
    enemies.add(musuh(100*i+100, 100))
while True:

    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    character.update(keys, width, height)
    screen.fill(white)
    bullets.update()
    enemies.update(character.pos)
    if len(enemies) == 0 and not wave_cleared:
        wave += 1
        max_musuh += 2
        wave_cleared = True
        print("Wave:", wave)
        for i in range(max_musuh):
            spawn_enemy()
    current_time = pygame.time.get_ticks()
    current_time = pygame.time.get_ticks()
    if current_time - last_spawn_time > spawn_delay and len(enemies) < max_musuh:
        spawn_enemy()
        last_spawn_time = current_time
    if len(enemies) > 0:
        wave_cleared = False
    
    for enemy in enemies:
        if character.hitbox.colliderect(enemy.rect):
            current_time = pygame.time.get_ticks()
        
            if current_time - character.iframe > character.iframe_duration:
                character.hp -= enemy.damage
                character.iframe = current_time
                print("HP Player:", character.hp)

    for bullet in bullets:
        hit_musuh = pygame.sprite.spritecollide(bullet, enemies, False)
    
        for enemy in hit_musuh:
            enemy.hp -= bullet.damage
            bullet.kill()

            if enemy.hp <= 0:
                enemy.kill()

    if character.hp <= 0:
        print("GAME OVER")
        pygame.quit()
        sys.exit()
    
    for bullet in bullets:
        bullet.draw(screen)
    character.draw(screen)
    enemies.draw(screen)
    hp_text = font.render(f'HP: {character.hp}', True, (0, 0, 0))
    screen.blit(hp_text, (10, 10))
    pygame.display.flip()
    

