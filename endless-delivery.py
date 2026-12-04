import pygame
from pygame.locals import *

pygame.init()

screen_width = 1400
screen_height = int(screen_width * 0.6)

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Endless Delivery")

clock = pygame.time.Clock()
FPS = 60

tile_size = 70

#Load Images
bg_img = pygame.image.load('img/Bg.png').convert()
bg_img = pygame.transform.scale(bg_img, (screen_width, screen_height))

def draw_grid():
    for col in range(screen_width // tile_size + 1):
        pygame.draw.line(screen, (255, 255, 255), (col * tile_size, 0), (col * tile_size, screen_height))
    for row in range(screen_height // tile_size + 1):
        pygame.draw.line(screen, (255, 255, 255),(0, row * tile_size), (screen_width, row * tile_size))

class World:
    def __init__(self,data):
        self.tile_list = []
        #Replace with platform tile later

        dirt_img = pygame.image.load('img/Dirt.png').convert_alpha()
        grass_img = pygame.image.load('img/Grass.png').convert_alpha()

        for row_index, row in enumerate(data):
            for col_index, tile in enumerate(row):
                if tile == 1:
                    img = pygame.transform.scale(dirt_img, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_index * tile_size
                    img_rect.y = row_index * tile_size
                    self.tile_list.append((img, img_rect))
                elif tile == 2:
                    img = pygame.transform.scale(grass_img, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_index * tile_size
                    img_rect.y = row_index * tile_size
                    self.tile_list.append((img, img_rect))
                

    def draw(self):
        for tile in self.tile_list:
            screen.blit(tile[0], tile[1])

                    

class Courier(pygame.sprite.Sprite):
    def __init__(self, x, y, scale_down, speed):
        pygame.sprite.Sprite.__init__(self)

        self.images_right = []
        self.images_left = []
        self.index = 0
        self.counter = 0

        for num in range(1, 5):
            img_right = pygame.image.load(f'img/Walk/Walk{num}.png').convert_alpha()
            new_width = img_right.get_width() // scale_down
            new_height = img_right.get_height() // scale_down
            img_right = pygame.transform.scale(img_right, (new_width, new_height))

            img_left = pygame.transform.flip(img_right, True, False)

            self.images_right.append(img_right)
            self.images_left.append(img_left)

        self.jump_right = []
        self.jump_left = []

        for num in range(1,3):
            jump_img = pygame.image.load(f'img/Jump/Jump2.png').convert_alpha()
            jump_w = jump_img.get_width() // scale_down
            jump_h = jump_img.get_height() // scale_down
            jump_img = pygame.transform.scale(jump_img, (jump_w, jump_h))

            self.jump_right.append(jump_img)
            self.jump_left.append(pygame.transform.flip(jump_img, True, False))

        self.direction = 1
        self.image = self.images_right[self.index]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = speed

        self.vel_y = 0
        self.in_air = True
        self.jumped = False
        self.last_jump_time = 0
        self.jump_cooldown = 250

    def update(self, tile_list):
        dx = 0
        dy = 0
        walk_cooldown = 8
        keys = pygame.key.get_pressed()

        # Move using Arrow Keys or WASD
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed
            self.counter += 1
            self.direction = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed
            self.counter += 1
            self.direction = 1

        
        if not (keys[pygame.K_LEFT] or keys[pygame.K_a] or keys[pygame.K_RIGHT] or keys[pygame.K_d]):
            self.counter = 0
            self.index = 0
            if self.direction == 1:
                self.image = self.images_right[self.index]
            else:
                self.image = self.images_left[self.index]

        # Cycle through walk animation frames
        if self.counter > walk_cooldown:
            self.counter = 0
            self.index += 1
            if self.index >= len(self.images_right):
                self.index = 0
            if self.direction == 1:
                self.image = self.images_right[self.index]
            else:
                self.image = self.images_left[self.index]

        # Jump with cooldown and single-press check
        current_time = pygame.time.get_ticks()
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]

        if (
            jump_pressed
            and not self.jumped
            and not self.in_air
            and current_time - self.last_jump_time >= self.jump_cooldown
        ):
            self.vel_y = -20
            self.in_air = True
            self.jumped = True
            self.last_jump_time = current_time

        if not jump_pressed:
            self.jumped = False

        # Gravity
        self.vel_y += 1
        if self.vel_y > 15:
            self.vel_y = 15
        dy += self.vel_y

        self.in_air = True

        # Horizontal collisions
        self.rect.x += dx
        for tile in tile_list:
            if tile[1].colliderect(self.rect):
                if dx > 0:
                    self.rect.right = tile[1].left
                elif dx < 0:
                    self.rect.left = tile[1].right

        # Vertical collisions
        self.rect.y += dy
        for tile in tile_list:
            if tile[1].colliderect(self.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile[1].top
                    self.vel_y = 0
                    self.in_air = False
                elif self.vel_y < 0:
                    self.rect.top = tile[1].bottom
                    self.vel_y = 0

        if self.in_air:
            jump_frame = 0 if self.vel_y < 0 else 1
            if self.direction == 1:
                self.image = self.jump_right[jump_frame]
            else:
                self.image = self.jump_left[jump_frame]


        # Player boundary
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > screen_width:
            self.rect.right = screen_width
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > screen_height:
            self.rect.bottom = screen_height

world_data = [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0],
    [0,0,0,0,0,0,0,1,2,1,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,1,2,1,0,0,0,0,2,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,2,1,1,2,1,1,1,2,1,1,2,2,1,1,2,1,1,2],
]

world = World(world_data)
player = Courier(2 * tile_size, 9 * tile_size, 6, 5)
    

run = True
while run:
    clock.tick(FPS)
#Update Player Position
    player.update(world.tile_list)
#Drawing BG
    screen.blit(bg_img, (0,0))
    world.draw()
    screen.blit(player.image, player.rect)
    draw_grid() #remove after level is built

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
            
    
    pygame.display.update()

pygame.quit()