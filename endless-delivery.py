import pygame
from pygame.locals import *

pygame.init()

screen_width = 1400
screen_height = int(screen_width * 0.7)

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Endless Delivery")



#Load Images
bg_img = pygame.image.load('img/Bg.png').convert()
bg_img = pygame.transform.scale(bg_img, (screen_width, screen_height))

class Courier(pygame.sprite.Sprite):
    def __init__(self, x, y, scale_down):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load('img/Walk/Walk1.png').convert_alpha()

        new_width = img.get_width() // scale_down
        new_height = img.get_height() // scale_down

        self.image = pygame.transform.scale(img, (new_width, new_height))
        self.rect = self.image.get_rect()
        self.rect.center = (x,y)

player = Courier(200, 200, 4.2)
    

run = True
while run:

    screen.blit(bg_img, (0,0))
    screen.blit(player.image, player.rect)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False


    pygame.display.update()

pygame.quit()