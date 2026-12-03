import pygame
from pygame.locals import *

pygame.init()

screen_width = 2000
screen_height = 2000

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Endless Delivery")

run = True
while run:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False