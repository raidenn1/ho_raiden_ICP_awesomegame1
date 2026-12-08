# This file was created by: Raiden Ho
# Code inspired by game dev Chris Bradfield who was inspired by Notch


#imports python & changes abbreviation to pg
import pygame as pg
from os import path

#imports sprites
from sprites import *

#imports settings
from settings import *

#imports utils
from utils import *

import math

from math import floor

import random

'''
Why are wer making game a class?
Why is it capitalized
What is init?
What is pass?

Data types: boolean, JSON, integer, strings
Input (events): Keyboard, mouse, right click, voice,
power button, eye tracking, camera, gyroscoping, electrostatic, location, volume
microphone - zelda game where you blow out a candle with the mic

Process: cursor position, position of the player, score, enemy position, velocity, 
aim in FPS,

Output: Graphics - things are drawn, sounds: jump, power, walking, haptics

GOALS: Zombie Survival game -- Last as long as many waves as you can 

RULES: Players take damage from the zombies and progresively gets harder 

FEEDBACK: I can shoot the zombies to survive

FREEDOM: You can move freely, dodge the zombies, and shoot them 


'''

# to do list
# fix player diagnal movement
# add player healthbar on the top
# add currency to progress with new weapons and abilities
# possibly add a boss
# add real progression
# add mini boss zombies
# new map version 2
# designated zombie spawns
# new hud


#game engine starting
class Game:
    # provides first attributes of the class
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print("game initialized...")
        pg.display.set_caption(TITLE)
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        pg.time.get_ticks()
        self.high_score = 0
        self.score = 0

        #round settings
        self.round_number = 0
        self.zombies_to_spawn = 0
        self.zombies_spawned = 0
        self.zombies_alive = 0
        self.round_active = False
        self.next_round_time = 0
        
    # responsible for images, audio, and things for use
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        
        self.img_dir = path.join(self.game_dir, 'images')
        self.snd_dir = path.join(self.game_dir, 'audio')
        self.map_img = pg.image.load(path.join(self.img_dir, "Map_Vers1.png")).convert()
        self.map_img_rect = self.map_img.get_rect(topleft=(0, 0))
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "completetask_0.mp3"))
        self.map = Map(path.join(self.game_dir, map))

        try:
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("hello world!")
            print("file created sucessfully!")

        except: FileExistsError
        print("File already exists")

        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = int(file.read())
            except:
                print("high score not read")
    # loads the sprites and tilemap       
    def new(self):
        self.load_data('level1.txt')
        print(self.map.data)
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_bullets = pg.sprite.Group()
        self.camera = Camera(self)
        
    
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Coin(self, col, row)
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self, col, row)
        # pg.mixer.music.load(path.join(self.snd_dir, "8_bit_music_background.wav"))
        # pg.mixer.music.play(loops=-1)
    # core game engine to keep running
    def run(self):
        #starts round 1
        self.start_round()
        self.playing = True
        while self.playing:
            # self.screen.blit(self.player.image, self.player.rect)

            # pg.draw.rect(self.screen, "red", self.player.hit_rect, width= 2)
            # pg.draw.rect(self.screen, "yellow", self.player.rect, width= 2)
            self.dt = self.clock.tick(FPS) / 1000
            self.events()
            self.update()
            self.draw()      
#           print(pg.time.get_ticks())

    # gets the user inputs            
    def events(self):
        for event in pg.event.get(): 
            if event.type == pg.QUIT:
                if self.score > self.high_score:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))

                if self.playing:
                    self.playing = False
                self.running = False

    def draw_text(self, text, size, color, x, y):
        # gets the font from the computer
        font_name = pg.font.match_font('arial')
        # creates the actual font that will be used
        font = pg.font.Font(font_name, size)
        # creates something that pygame can actually use to draw
        text_surface = font.render(text, True, color)
        # creates a rectangle around the text that can keep track
        text_rect = text_surface.get_rect()
        # positions with x and y
        text_rect.midtop = (x,y)
        # actually draws it on the screen
        self.screen.blit(text_surface, text_rect)

    # updates all sprites
    def update(self):
        #constantly checking if a round is active
        self.check_round()
        #zombies spawning
        self.zombie_spawning()
        self.all_sprites.update()
        

    # draws FPS on screen
    def draw(self):
        # this order matters -- first things are on the bottom because they are the 'first' to be drawn
        # the last lines in this method are drawn on top or last
        self.screen.fill(BLACK)
        map_offset = self.map_img_rect.topleft - self.camera.offset
        self.screen.blit(self.map_img, map_offset)
        # self.all_sprites.draw(self.screen)
        self.camera.custom_draw()
        self.draw_text(f"Round: {self.round_number}", 24, WHITE, WIDTH/2, HEIGHT/12)
        self.draw_text(f"Zombies Left: {self.zombies_alive + self.zombies_to_spawn}", 24, WHITE, WIDTH/2, HEIGHT/7)
        self.draw_text(f"Health: {self.player.health}", 24, WHITE, WIDTH/2, HEIGHT/2)
        # self.draw_text("Frames per second: " + str(floor(1/self.dt) ), 24, WHITE, WIDTH/2, HEIGHT/4)
        # self.draw_text(f"Coins:{self.player.coins}", 24, WHITE, WIDTH/2, HEIGHT/7)
        # self.draw_text(f"Score:{self.score}", 24, WHITE, WIDTH/2, HEIGHT/8)
        # self.draw_text(f"High Score:{self.high_score}", 24, WHITE, WIDTH/2, HEIGHT/12)
        pg.display.flip()

    

    def start_round(self):
        #makes roud higher
        self.round_number += 1
        #calculation for zombies each round +3
        self.zombies_to_spawn = 5 + (self.round_number - 1) * 3
        #turns True when the round is started to let-
        #-check round to not start another
        self.round_active = True
        print(self.round_number)
        
    #Increase round number
    #Determine how many zombies this round has
    #Reset spawned zombie counter


    def spawn_zombies(self):
        #makes zombies spawn based on calculations from earlier
        for i in range(self.zombies_to_spawn):
            #x and y are random *will change
            x = random.randint(1, 30)
            y = random.randint(1, 30)
            #spawns mob
            Mob(self, x, y)
            #counter for amount of zombies alive 
            self.zombies_alive += 1
            #makes sure round is still active
            self.round_active = True
        # print("Zombie Spawned")

    #Spawn zombies gradually


    def check_round(self):
        #if there are no zombies turn off round
        if self.zombies_alive == 0 and self.zombies_to_spawn == 0 and self.round_active:
            self.round_active = False
        #if round is not active start another
        #will fix this up to be a little more smoother
        if self.round_active == False:
            self.start_round()


    def zombie_spawning(self):
        #if the round is active
        if self.round_active:
            #when the round is active only spawn 8 at a time
            #this prevents lag
            while self.zombies_alive < 8 and self.zombies_to_spawn > 0:
                x = random.randint(1, 30)
                y = random.randint(1, 30)
                Mob(self, x, y)
                self.zombies_alive += 1
                #removes from how many zombies are left to spawn
                self.zombies_to_spawn -= 1






# game class instantiated
if __name__ == "__main__":
    g = Game()

while g.running:
    g.new()
    g.run()