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
# fix player diagnal movement -- Done
# add player healthbar on the top -- Done
# add currency to progress with new weapons and abilities -- Quater Done
# possibly add a boss
# add real progression
# add mini boss zombies
# new map version 2
# designated zombie spawns 
# new hud -- Done




# Dylan's Review
# 1. Add a Shop with Coins
# 2. Show invincibility animation
# 3. Make clear when zombies spawn

# Nathan's Review
# 1. Regenerate Health
# 2. Fix player Health
# 3. Every couple Rounds spawn boss
# 4. Different variation of zombies
# 5. Change Map
# 6. Add Armor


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
        self.round_cooldown = False
        self.round_cooldown_start = 0
        #self in shop is True
        #draw the screen, if false draw game
        self.in_shop = False
        self.weapon = "pistol"

        #delay in beggning of game
        self.start_delay = True
        self.start_timer = pg.time.get_ticks()


        #game over screen
        self.game_over = False
        self.damage_dealt = 0
        self.zombies_killed = 0


        #asked Ai to help reduce lag when in my shop
        #bc there is a lot of text that is used
        #creating a font dictionary will stop every time I draw text creating a new object
        self.fonts = {}

    # responsible for images, audio, and things for use
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        self.snd_dir = path.join(self.game_dir, 'audio')

        self.coin_img = pg.image.load(path.join(self.img_dir, "coin_img.png")).convert_alpha()   
        #resize                                                          
        self.coin_img = pg.transform.scale(self.coin_img, (50, 50))
        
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
        # self.start_round()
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
            #if player presses key
            if event.type == pg.KEYDOWN: 
            # and self.round_cooldown:

            #only able to open shop during round cooldown
                if event.key == pg.K_e:
                # and self.round_cooldown:
                    self.in_shop = True

            #close shop
                if event.key == pg.K_ESCAPE:
                    self.in_shop = False   

            # shop items for purchase
            if event.type == pg.KEYDOWN:
                #shop buys
                if event.key == pg.K_1:
                    self.buy_weapon("pistol", 0)

                if event.key == pg.K_2:
                    self.buy_weapon("shotgun", 1800)

                if event.key == pg.K_3:
                    self.buy_weapon("rifle", 1800)

                if event.key == pg.K_4:
                    self.buy_weapon("sniper", 2400)

                if event.key == pg.K_5:
                    self.buy_health() 

                if event.key == pg.K_6:
                    self.buy_health_upgrade()

                if event.key == pg.K_7:
                    self.buy_damage_upgrade()

                if event.key == pg.K_8:
                    self.buy_speed_upgrade()

                if event.key == pg.K_9:
                    self.buy_fire_rate_upgrade()
    #learned default parameters very useful
    def draw_text(self, text, size, color, x, y, font="arial"):

        #used ai for prompting bc when in shop there is a bunch of text that creates more and more fonts that lag my game
        #font caching
        #creates tuple of font name & size
        #we use this for same fonts but diff sizes
        #creates font object and saves into dictionary 
        # *** my previous font method was to keep making it instead of resuing it which made lag
        key = (font, size)

        #this goes back to our dictionary to check if we have it
        if key not in self.fonts:
            #finds font on my surface
            font_name = pg.font.match_font(font)
            #creates font  object and saves to dictionary
            self.fonts[key] = pg.font.Font(font_name, size)

        #instead of creating more and more font objects we use one now 
        #retrieves font
        font = self.fonts[key]



        # gets the font from the computer

        # font_name = pg.font.match_font(font)

        # # creates the actual font that will be used

        # font = pg.font.Font(font_name, size)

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
        #if the game is over
        #return immediately exits the game ending into a frozen stop
        #freezes update and keeps draw to keep backgroudn
        if self.game_over:
            return

        #constantly checking if a round is active
        self.check_round()
        #zombies spawning
        self.zombie_spawning()
        self.all_sprites.update()
        self.check_start()
        #if player reaches 0 game over
        if self.player.health <= 0:
            self.game_over = True

    def draw_game_over(self):
        #draws the game behind the overlay
        self.draw_game()

        #transparent black overlay
        overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        #overlay
        overlay.fill((0, 0, 0, 180))
        #draws onto screen
        self.screen.blit(overlay, (0, 0))

        #game over title
        self.draw_text("GAME OVER", 65, RED, WIDTH // 2, 100, "Trebuchet MS")

        #game statistics
        self.draw_text(f"Round Reached: {self.round_number}", 32, WHITE, WIDTH // 2, 250, "Trebuchet MS")
        self.draw_text(f"Damage Dealt: {self.damage_dealt}", 32, WHITE, WIDTH // 2, 310, "Trebuchet MS")
        self.draw_text(f"Zombies Killed: {self.zombies_killed}", 32, WHITE, WIDTH // 2, 370, "Trebuchet MS")

        #instructions
        self.draw_text("Thanks for playing!", 24, WHITE, WIDTH // 2, 450, "Trebuchet MS")
        self.draw_text("Created By: Raiden Ho", 18, WHITE, WIDTH // 2, 500, "Trebuchet MS")
        
    
    #draw shop
    def draw_shop(self):
            self.draw_game()

            #Transparent black overlay from google search
            overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (0, 0))

            #text for UI
            self.draw_text("SURVIVOR SHOP", 50, WHITE, WIDTH // 2, 60, "Trebuchet MS")

            self.draw_text(f"Coins: {self.player.coins}", 32, YELLOW, WIDTH // 2, 140, "Trebuchet MS")

            self.draw_text("Press ESC to close", 24, WHITE, WIDTH // 2, HEIGHT - 60, "Trebuchet MS")

            #weapons -- Pistol
            self.draw_text("Weapons:", 32, RED, 175, 35, "Trebuchet MS")
            self.draw_text("Pistol $0", 32, WHITE, 175, 80, "Trebuchet MS")
            self.draw_text("Stats:", 24, WHITE, 95, 120, "Trebuchet MS")
            self.draw_text("DMG 25 / SPEED 12 / RATE 20", 20, WHITE, 195, 145, "Trebuchet MS")
            self.draw_text("Press 1 to buy", 20, WHITE, 180, 170, "Trebuchet MS")

            #values +30, +25,+25
           
            #shotgun
            self.draw_text("Shotgun $1800", 32, WHITE, 200, 230, "Trebuchet MS")
            self.draw_text("Stats:", 24, WHITE, 95, 260, "Trebuchet MS")
            self.draw_text("DMG 12 / SPEED 10 / RATE 50", 20, WHITE, 195, 285, "Trebuchet MS")
            self.draw_text("Press 2 to buy", 20, WHITE, 180, 310, "Trebuchet MS")
            
           
            #rifle
            self.draw_text("Rifle $1800", 32, WHITE, 200, 370, "Trebuchet MS")
            self.draw_text("Stats:", 24, WHITE, 95, 400, "Trebuchet MS")
            self.draw_text("DMG 15 / SPEED 15 / RATE 7", 20, WHITE, 190, 425, "Trebuchet MS")
            self.draw_text("Press 3 to buy", 20, WHITE, 180, 450, "Trebuchet MS")
            
            #sniper
            self.draw_text("Sniper $2400", 32, WHITE, 200, 510, "Trebuchet MS")
            self.draw_text("Stats:", 24, WHITE, 95, 540, "Trebuchet MS")
            self.draw_text("DMG 125 / SPEED 20 / RATE 70", 20, WHITE, 195, 565, "Trebuchet MS")
            self.draw_text("Press 4 to buy", 20, WHITE, 180, 590, "Trebuchet MS")


            #health
            self.draw_text("Health +25 ($500)", 32, GREEN, WIDTH / 2, 180, "Trebuchet MS")
            self.draw_text("Press 5 to buy", 20, WHITE, WIDTH / 2, 220, "Trebuchet MS")
            
            #health multipler 
            self.draw_text("Multipliers:", 32, RED, 830, 30, "Trebuchet MS")
            self.draw_text("Max Health +10", 32, GREEN, 830, 70, "Trebuchet MS")
            self.draw_text(f"Cost: ${self.player.health_upgrade_cost}", 24, WHITE, 830, 110, "Trebuchet MS")
            self.draw_text("Press 6 to buy", 20, WHITE, 830, 140, "Trebuchet MS")

            #damage multipler
            self.draw_text("Damage +10%", 32, GREEN, 830, 200, "Trebuchet MS")
            self.draw_text(f"Cost: ${self.player.damage_upgrade_cost}",24, WHITE, 830, 240, "Trebuchet MS")
            self.draw_text("Press 7 to buy", 20, WHITE, 830, 270, "Trebuchet MS")

            #speed multipler
            self.draw_text("Player Speed +10%", 32, GREEN, 830, 330, "Trebuchet MS")
            self.draw_text(f"Cost: ${self.player.speed_upgrade_cost}",24, WHITE, 830, 370, "Trebuchet MS")
            self.draw_text("Press 8 to buy", 20, WHITE, 830, 400, "Trebuchet MS")

            #bullet speed multiplier
            self.draw_text("Fire rate +10%", 32, GREEN, 830, 460, "Trebuchet MS")
            self.draw_text(f"Cost: ${self.player.fire_rate_upgrade_cost}",24, WHITE, 830, 500, "Trebuchet MS")
            self.draw_text("Press 9 to buy", 20, WHITE, 830, 530, "Trebuchet MS")
            
    # draws game
    def draw_game(self):
        # this order matters -- first things are on the bottom because they are the 'first' to be drawn
        # the last lines in this method are drawn on top or last
        self.screen.fill(BLACK)
        map_offset = self.map_img_rect.topleft - self.camera.offset
        self.screen.blit(self.map_img, map_offset)
        # self.all_sprites.draw(self.screen)
        self.camera.custom_draw()

        #round text
        # pg.draw.rect(self.screen, "BLACK", (410, 50, PLAYER_HEALTHBAR_WIDTH , PLAYER_HEALTHBAR_HEIGHT *1.7))
        self.draw_text(f"Round: {self.round_number}", 32, WHITE, WIDTH/2, HEIGHT/7, "Consolas")
        self.draw_text(f"Zombies Left: {self.zombies_alive + self.zombies_to_spawn}", 32, RED, WIDTH/2, HEIGHT/12, "Consolas")

        #coins
        #coin img
        # self.coin_img = pg.image.load(path.join(self.img_dir, "coin_img.png")).convert_alpha()   
        # #resize                                                          
        # self.coin_img = pg.transform.scale(self.coin_img, (50, 50))
        #draw coin text
        self.draw_text(f"{self.player.coins}", 32, YELLOW, 100, 625, "Trebuchet MS")
        #draws it on screen w/ x&y coordinates
        self.screen.blit(self.coin_img, (25, 620))


        #tutorial text
        self.draw_text(f"WASD to move", 18, WHITE, 500, 700, "Consolas")
        self.draw_text(f"SPACE/CLICK to shoot", 18, WHITE, 500, 715, "Consolas")
        self.draw_text(f"SURVIVE AS MANY WAVES", 18, WHITE, 500, 730, "Consolas")

        #healthbar
        #border part
        pg.draw.rect(self.screen, "BLACK", (50, 692, PLAYER_HEALTHBAR_WIDTH * 1.2, PLAYER_HEALTHBAR_HEIGHT* 1.7))
        #red part
        pg.draw.rect(self.screen, "RED", (70, 700, PLAYER_HEALTHBAR_WIDTH, PLAYER_HEALTHBAR_HEIGHT))
        #healthpart of healthbar
        pg.draw.rect(self.screen, "GREEN", (70, 700, PLAYER_HEALTHBAR_WIDTH * (self.player.health / self.player.max_health), PLAYER_HEALTHBAR_HEIGHT))
        #heart sprite
        self.screen.blit(self.player.heart, (25, 688))
        #health bar text
        self.draw_text(f"{self.player.health}/{self.player.max_health}", 24, BLACK, 175, 697, "Trebuchet MS")
        
        # self.draw_text("Frames per second: " + str(floor(1/self.dt) ), 24, WHITE, WIDTH/2, HEIGHT/4)
        # self.draw_text(f"Coins:{self.player.coins}", 24, WHITE, WIDTH/2, HEIGHT/7)
        # self.draw_text(f"Score:{self.score}", 24, WHITE, WIDTH/2, HEIGHT/8)
        # self.draw_text(f"High Score:{self.high_score}", 24, WHITE, WIDTH/2, HEIGHT/12)

        #10 second start before game
        if self.start_delay:
            elapsed_time = pg.time.get_ticks() - self.start_timer
            countdown = 10 - (elapsed_time // 1000)
            self.draw_text(f"GAME STARTING IN: {countdown}", 36, WHITE, 500, 300, "Trebuchet MS")

        if self.round_cooldown:
            elapsed_time = pg.time.get_ticks() - self.round_cooldown_start
            countdown = 15 - (elapsed_time // 1000)
            self.draw_text(f"NEXT ROUND IN: {countdown}", 36, WHITE, 800, 150, "Trebuchet MS")
            self.draw_text(f"Press E to visit Shop", 24, WHITE, 800, 190, "Trebuchet MS")

        #weapon display
        self.draw_text(f"Weapon: {self.weapon.capitalize()}", 32, WHITE, 850, 700, "Trebuchet MS")

    #buy weapon function 
    def buy_weapon(self, weapon, cost):
        if self.player.coins >= cost:
            self.player.coins -= cost
            self.weapon = weapon
        #     print("Weapon purchased!")
        # else:
        #     print("Not enough coins!")

    def buy_health(self):
        if self.player.coins >= 500 and self.player.health < self.player.max_health:
            self.player.coins -= 500

            self.player.health += 25

        #Prevent health from going over maximum
        #min selects lowest value
            self.player.health = min(self.player.health, self.player.max_health)

    #after this damage upgrade I just copied and pasted this for the other multipliers
    #same in player init I just copy and pasted code after I got one working
    def buy_damage_upgrade(self):
        if self.player.coins >= self.player.damage_upgrade_cost:
            self.player.coins -= self.player.damage_upgrade_cost

            #ncrease damage multiplier by 10%
            self.player.damage_multiplier *= 1.1
            #makes next purchase more expensive exponentially
            self.player.damage_upgrade_cost = int(self.player.damage_upgrade_cost * 1.5)
            

    def buy_health_upgrade(self):
        if self.player.coins >= self.player.health_upgrade_cost:
            self.player.coins -= self.player.health_upgrade_cost

            #max health being added
            self.player.max_health += self.player.health_upgrade_amount
            self.player.health += self.player.health_upgrade_amount

            #upgrade gets higher exponentially
            self.player.health_upgrade_cost = int(self.player.health_upgrade_cost * 1.5)

    def buy_speed_upgrade(self):
        if self.player.coins >= self.player.speed_upgrade_cost:
            self.player.coins -= self.player.speed_upgrade_cost
            #10% increase
            self.player.speed_multiplier *= 1.1
            self.player.speed_upgrade_cost = int(self.player.speed_upgrade_cost * 1.5)


    def buy_fire_rate_upgrade(self):
        if self.player.coins >= self.player.fire_rate_upgrade_cost:
            self.player.coins -= self.player.fire_rate_upgrade_cost
            #i changed it to 1.2 here bc 1.1 was a little too low to notice
            #but i kept 10% on the screen to make the player think that 10% is balanced and good
            self.player.fire_rate_multiplier *= 1.2
            self.player.fire_rate_upgrade_cost = int(self.player.fire_rate_upgrade_cost * 1.5)

    def draw(self):
        #choose which display to select
        #if player is able to select shop draw it
        #rewritten draw function
        #automatically does into game but selects one depending on events
        if self.game_over:
            self.draw_game_over()
        #auto selects game
        elif self.in_shop:
            self.draw_shop()

        else:
            self.draw_game()
        

        #updates display
        pg.display.flip()

    #the round logic is
    #the game starts on round 1, and is constantly checking if there are no zombies left alive/to spawn
    #if none alive/to spawn start another round
    #each time start_round() is called zombies are to get more health and more to spawn 
    



    def start_round(self):
        #makes roud higher
        self.round_number += 1
        #calculation for zombies each round +3
        # self.zombies_to_spawn = 5 + (self.round_number - 1) * 3
        #makes zombies spawn exponentially
        #math used by videos/ai
        self.zombies_to_spawn = int(5 * (1.3 ** (self.round_number - 1)))
        #turns True when the round is started to let-
        #-check round to not start another
        self.round_active = True
        print(self.round_number)
        #zombie health increases eahc round
        self.zombie_health = ZOMBIE_HEALTH + (self.round_number - 1) * 15
        
    #Increase round number
    #Determine how many zombies this round has
    #Reset spawned zombie counter


    def spawn_zombies(self):
        #makes zombies spawn based on calculations from earlier
        if self.round_active:
            #zombies spawn 8 at a time
            while self.zombies_alive < 8 and self.zombies_to_spawn > 0:
            #keep choosing random coordinates
                while True:
            #x and y are random *will change
                    x = random.randint(1, 30)
                    y = random.randint(1, 30)
                    #convert tile coordinates into pixel coordinates
                    spawn_pos = pg.math.Vector2(x * TILESIZE, y * TILESIZE)
                    ##check distance between zombie and player
                    if spawn_pos.distance_to(self.player.pos) > 300:
                        break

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
        if self.zombies_alive == 0 and self.zombies_to_spawn == 0 and self.round_active and not self.start_delay:
            self.round_active = False
            #when all zombies die cooldown starts
            self.round_cooldown = True
            self.round_cooldown_start = pg.time.get_ticks()


        #check cooldown
        if self.round_cooldown:
            elapsed_time = pg.time.get_ticks() - self.round_cooldown_start

        #if 5 seconds goes by turn off cooldown and start round
            if elapsed_time >= 15000:
                self.round_cooldown = False
                self.in_shop = False
                self.start_round()

    # 10 second start delay  
    def check_start(self):
        if self.start_delay:
            elapsed_time = pg.time.get_ticks() - self.start_timer

            if elapsed_time >= 10000:
                self.start_delay = False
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