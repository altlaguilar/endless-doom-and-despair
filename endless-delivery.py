import pygame
from pygame.locals import *

pygame.init()

pygame.mixer.init()
pygame.mixer.music.load('img/Togetherness.mp3')
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(-1)

#Cure pickup sound
cure_sound = pygame.mixer.Sound('img/pickupCure.wav')
cure_sound.set_volume(0.4)

screen_width = 1400
screen_height = int(screen_width * 0.6)

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Endless Delivery")

clock = pygame.time.Clock()
FPS = 60

tile_size = 35

#Load Images
bg_img = pygame.image.load('img/Bg.png').convert()
bg_img = pygame.transform.scale(bg_img, (screen_width, screen_height))
bg_img_flip = pygame.transform.flip(bg_img, True, False)

coin_icon = pygame.image.load('img/Coin.png').convert_alpha()
coin_icon = pygame.transform.scale(coin_icon, (35, 35))

restart_img = pygame.image.load('img/Button2.png').convert_alpha()
restart_img = pygame.transform.scale(restart_img, (100, 60))
restart_rect = restart_img.get_rect()

def draw_grid(camera_x):
    start_col = int(camera_x // tile_size)
    end_col = int((camera_x + screen_width) // tile_size) + 1
    for col in range(start_col, end_col + 1):
        x = col * tile_size - camera_x
        pygame.draw.line(screen, (255, 255, 255), (x, 0), (x, screen_height))
    for row in range(screen_height // tile_size + 1):
        pygame.draw.line(screen, (255, 255, 255), (0, row * tile_size), (screen_width, row * tile_size))

class World:
    def __init__(self,data):
        self.tile_list = []
        self.collectible_rect = None
        self.door_rect = None
        self.door_unlocked = False
        self.level_width = len(data[0]) * tile_size

        dirt_img = pygame.image.load('img/Dirt.png').convert_alpha()
        grass_img = pygame.image.load('img/Grass.png').convert_alpha()


#Cure load in imf
        try:
            self.collectible_img = pygame.image.load('img/Cure.png').convert_alpha()
            self.collectible_img = pygame.transform.scale(self.collectible_img, (45, 45))
        except FileNotFoundError:
            self.collectible_img = pygame.Surface((tile_size, tile_size))
            self.collectible_img.fill((255, 215, 0))

#Coin Image
        try: 
             self.coin_img = pygame.image.load('img/Coin.png').convert_alpha()
             self.coin_img = pygame.transform.scale(self.coin_img,(30,30))
        except FileNotFoundError:
            self.coin_img = pygame.Surface((30,30))
            self.coin_img.fill((255, 215, 0))

        self.coin_rects = []
#Door Load in img

        try:
            self.door_img = pygame.image.load('img/DoorExit.png').convert_alpha()
            self.door_img = pygame.transform.scale(self.door_img, (140, 210))
        except FileNotFoundError:
            self.door_img = pygame.Surface((tile_size, tile_size * 2))
            self.door_img.fill((139, 69, 19))

        try:
            self.acid_img = pygame.image.load('img/Acid.png').convert_alpha()
            self.acid_img = pygame.transform.scale(
                self.acid_img, (tile_size, tile_size)
            )
        except FileNotFoundError:
            self.acid_img = pygame.Surface((tile_size, tile_size))
            self.acid_img.fill((0, 255, 0))

        self.acid_rects = []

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
                elif tile == 3:
                    # Single collectible
                    self.collectible_rect = self.collectible_img.get_rect()
                    self.collectible_rect.x = col_index * tile_size
                    self.collectible_rect.y = row_index * tile_size
                elif tile == 4:
                    # Door (2 tiles tall, anchored to the bottom of the tile)
                    self.door_rect = self.door_img.get_rect()
                    self.door_rect.x = col_index * tile_size
                    self.door_rect.bottom = (row_index + 1) * tile_size
                elif tile == 5:
                    acid_rect = pygame.Rect(
                    col_index * tile_size,
                    row_index * tile_size,tile_size, tile_size)
                    self.acid_rects.append(acid_rect)
                elif tile == 6:
                    #Coin
                    coin_rect = self.coin_img.get_rect()
                    coin_rect.x = col_index * tile_size
                    coin_rect.y = row_index * tile_size
                    self.coin_rects.append(coin_rect)
                

    def draw(self, camera_x):
        for tile in self.tile_list:
            screen.blit(tile[0], (tile[1].x - camera_x, tile[1].y))

        if self.collectible_rect is not None:
            screen.blit(self.collectible_img, (self.collectible_rect.x - camera_x, self.collectible_rect.y))

        # Draw door only after the collectible is picked up
        if self.door_unlocked and self.door_rect is not None:
            screen.blit(self.door_img, (self.door_rect.x - camera_x, self.door_rect.y))

        for acid in self.acid_rects:
            screen.blit(self.acid_img, (acid.x - camera_x, acid.y))

        for coin in self.coin_rects:
            screen.blit(self.coin_img, (coin.x - camera_x, coin.y))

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

        jump_img = pygame.image.load(f'img/Jump/Jump2.png').convert_alpha()
        jump_w = jump_img.get_width() // scale_down
        jump_h = jump_img.get_height() // scale_down

        self.jump_right = pygame.transform.scale(jump_img, (jump_w, jump_h))
        self.jump_left = pygame.transform.flip(self.jump_right, True, False)
        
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

    def update(self, tile_list, level_width):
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
            self.vel_y = -16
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
            if self.direction == 1:
                self.image = self.jump_right
            else:
                self.image = self.jump_left


        # Player boundary
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > level_width:
           self.rect.right = level_width
        if self.rect.top < 0:
           self.rect.top = 0
        if self.rect.bottom > screen_height:
            self.rect.bottom = screen_height


class Zombie(pygame.sprite.Sprite):
    def __init__(self, x, y, scale_down, speed, patrol_distance):
        pygame.sprite.Sprite.__init__(self)

        self.images_right = []
        self.images_left = []

        self.index = 0
        self.counter = 0

        for num in range(1, 5):
            img = pygame.image.load(f'img/Zombie/Walk{num}.png').convert_alpha()

            new_width = int(img.get_width() / scale_down)
            new_height = int(img.get_height() / scale_down)

            img = pygame.transform.scale(img, (new_width, new_height))

            self.images_right.append(img)
            self.images_left.append(pygame.transform.flip(img, True, False))

        self.direction = 1

        self.image = self.images_right[self.index]

        self.rect = self.image.get_rect()

        self.rect.width = int(self.rect.width * 0.5)
        self.rect.height = int(self.rect.height * 0.7)

        self.rect.midbottom = (x,y)


        self.start_x = x
        self.patrol_distance = patrol_distance
        self.speed = speed


    def update(self):

        #Move zombie left and right
        self.rect.x += self.speed * self.direction

        if self.rect.x >= self.start_x + self.patrol_distance:
            self.direction = -1

        elif self.rect.x <= self.start_x:
            self.direction = 1

        #Walking animation
        self.counter += 1

        if self.counter > 8:
            self.counter = 0
            self.index += 1

            if self.index >= len(self.images_right):
                self.index = 0

        #Face the correct direction
        if self.direction == 1:
            self.image = self.images_right[self.index]
        else:
            self.image = self.images_left[self.index]


def restart_game():
    global world, player, zombies, delivered, dead, coins_collected

    world = World(world_data)

    coins_collected = 0

    player = Courier(4 * tile_size, 20 * tile_size, 5.5, 5)

    zombies = [
    Zombie(12 * tile_size, 21 * tile_size, 5.5, 2, 10 * tile_size),
    Zombie(45 * tile_size, 21 * tile_size, 5.5, 2, 8 * tile_size),
    Zombie(75 * tile_size, 21 * tile_size, 5.5, 3, 10 * tile_size)
]

    delivered = False
    dead = False


world_data = [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,1,2,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,1,2,0,0,0,0,0,2,1,1,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,1,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,6,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,0,0,0,0,0,1,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,0,0,1,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,2,0,0,0,0,0,0,6,0,0,6,0,0,6,0,0,6,0,0,6,0,0,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,2,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,0,0,0,0,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,2,1,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,0,0,0,0],
    [1,2,2,1,1,2,1,2,1,1,1,2,2,1,1,2,1,1,1,2,2,1,1,1,2,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,1,1,2,1,1,1,1,1,1,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,1,1,2,2,2,1,1,1,2,1,2,1,1,1,2,2,2,1,1,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,1,1,2,1,1,2,1,1,1,1,2,1,2,1,1,2,1,1,1,1,1,1,2,2,2,1,1,1,1,2,1,2,1,1,2,1,2,1],
]

world = World(world_data)
player = Courier(4 * tile_size, 20 * tile_size, 5.5, 5)
zombies = [
    Zombie(12 * tile_size, 21 * tile_size, 5.5, 2, 10 * tile_size),
    Zombie(45 * tile_size, 21 * tile_size, 5.5, 2, 8 * tile_size),
    Zombie(75 * tile_size, 21 * tile_size, 5.5, 3, 10 * tile_size)
]

font = pygame.font.SysFont(None, 40)
delivered = False
dead = False

coins_collected = 0

game_running = True


while game_running:

    run = True

    while run and game_running:
        clock.tick(FPS)

        player.update(world.tile_list, world.level_width)
        for zombie in zombies:
            zombie.update()

        # Acid collision
        for acid in world.acid_rects:
            if player.rect.colliderect(acid):
                dead = True
                run = False
                break

        # Zombie collision
        for zombie in zombies:
            if player.rect.colliderect(zombie.rect):
               dead = True
               run = False
               break

        #Collectible
        if world.collectible_rect is not None and player.rect.colliderect(world.collectible_rect):
            cure_sound.play()
            world.collectible_rect = None
            world.door_unlocked = True

        #For Coin Collection
        for coin in world.coin_rects[:]:
            if player.rect.colliderect(coin):
                world.coin_rects.remove(coin)
                coins_collected += 1


        #Check delivery door
        if world.door_unlocked and world.door_rect is not None and player.rect.colliderect(world.door_rect):
            delivered = True
            run = False

        #Camera
        camera_x = player.rect.centerx - screen_width // 2
        camera_x = max(0, min(camera_x, world.level_width - screen_width))

        #Bg
        parallax_speed = 0.15
        cycle_width = screen_width * 2
        bg_x = -(camera_x * parallax_speed) % cycle_width

        screen.blit(bg_img, (bg_x - cycle_width, 0))
        screen.blit(bg_img_flip, (bg_x - screen_width, 0))
        screen.blit(bg_img, (bg_x, 0))
        screen.blit(bg_img_flip, (bg_x + screen_width, 0))

        # Draw world and characters
        world.draw(camera_x)

        for zombie in zombies:
            screen.blit(zombie.image, (
               zombie.rect.x - camera_x,
               zombie.rect.y
    ))


        screen.blit(player.image, (
            player.rect.x - camera_x,
            player.rect.y
        ))

        # Status UI
        if delivered:
            status_text = font.render("Delivery Complete!", True, (50, 220, 50))
        elif world.door_unlocked:
            status_text = font.render("Hurry the doctors need this additive...", True, (255, 255, 255))
        else:
            status_text = font.render("Find the green cure to unlock the drop-off", True, (255, 255, 255))

        screen.blit(status_text, (20, 20))

        screen.blit(coin_icon, (screen_width - 130, 15))

        coin_text = font.render(str(coins_collected), True, (255, 255, 255))
        screen.blit(coin_text, (screen_width - 85, 18))

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                game_running = False

        pygame.display.update()

    if not game_running:
        break

    # End screen
    if delivered:
        screen.fill((0, 0, 0))
        end_text = font.render("The Cure Has Been Delivered (¬ ´ཀ` )¬", True, (50, 220, 50))

    elif dead:
        screen.fill((0, 0, 0))
        end_text = font.render("You Are Dead (×_×;)", True, (255, 0, 0))

    else:
        continue

    text_rect = end_text.get_rect(
        center=(screen_width // 2, screen_height // 2 - 80)
    )

    screen.blit(end_text, text_rect)

    # Restart button
    restart_rect.center = (screen_width // 2, screen_height // 2)
    screen.blit(restart_img, restart_rect)

    pygame.display.flip()

    # Wait for restart or quit
    waiting = True

    while waiting:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                waiting = False
                game_running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_rect.collidepoint(event.pos):
                    restart_game()
                    waiting = False

        clock.tick(60)
pygame.mixer.music.stop()
pygame.quit()
