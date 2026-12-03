import pygame
from pygame.locals import *

pygame.init()

screen_width = 800
screen_height = 800

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Endless Delivery")


#Load Images
bg_img = pygame.image.load('img/Bg.png')
bg_img = pygame.transform.scale(bg_img, (screen_width, screen_height))

run = True
while run:


    screen.blit(bg_img, (0,0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False


    pygame.display.update()

pygame.quit()