import pygame as pg
from settings import *
from pygame.sprite import Sprite
from utils import *

from random import randint

from os import path

vec = pg.math.Vector2

import math

#one as in sprite 1 and 2 as in sprite 2
def collide_hit_rect(one, two):
    #one hit rect is players collsion rectangle --- two.rect is the walls rectangle
    return one.hit_rect.colliderect(two.rect)

#checks for object, group of walls, and dir for direction x and y
def collide_with_walls(sprite, group, dir):
    #check for x collision horizontally
    if dir == 'x':
        #checking to see if we've collided with hitrects
        #sprite is player, group is wall, false is to not delete, collide hit rect is our custom func.
        #result stores this in hits, if hits is 0 hits is empty
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            #if the player did hit something this line runs
            #this line checks to see if we are approaching from the left of the wall
            #right of player center
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
                #does the same thing for opposite side
                #checks if the player is approaching from the right side of the wall
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            #stops horizontal movement
            #updates collision rectangle to match correct position
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    #nearly same thing but for the Y axis (vertical)
    if dir == 'y':
 #checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            #this line checks to see if we're above the wall
            #if the wall is below the player, the player is repositioned above the wall
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - 5 - sprite.hit_rect.height / 2
                #if wall is above player, reposition down
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.width / 2
            #stops vertical movement
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

#New functions/classes created since the first day of making my game
#Reworked Player, Bullet, Camera, Reworked Mob



# player sprite
class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game


        #68-77 is old code i kept it because it was a major part of my game at one point
        # self.spritesheet = Spritesheet(path.join(self.game.img_dir, "Player_Shotgun.png"))
        # self.load_images()
        # self.image = pg.Surface((0, 0))
        # self.image = self.spritesheet.get_image(0,0,TILESIZE * 2, TILESIZE *2)
        
        # ----- ai help with line -----
        # convert alpha to help w/ transparency
        # self.image = pg.image.load(path.join(self.game.img_dir, "Player_Shotgun.png")).convert_alpha()
        #resize

        #loads all possible player images
        self.player_images = {"pistol": pg.image.load(path.join(self.game.img_dir, "Player_Pistol.png")).convert_alpha(),
                            "shotgun": pg.image.load(path.join(self.game.img_dir, "Player_Shotgun.png")).convert_alpha(),
                            "rifle": pg.image.load(path.join(self.game.img_dir, "Player_Rifle.png")).convert_alpha(),
                            "sniper": pg.image.load(path.join(self.game.img_dir, "Player_Sniper.png")).convert_alpha()}


        #set starting weapon
        self.current_weapon = self.game.weapon
        #normal just rescales image like earlier but makes sure its weapon
        self.base_player_image = pg.transform.scale(self.player_images[self.current_weapon], (96, 72))

        # self.image = pg.transform.smoothscale(self.image, (96, 72))
        self.image = self.base_player_image
      

        #player heart sprite
        self.heart = pg.image.load(path.join(self.game.img_dir, "heart.png")).convert_alpha()
        self.heart = pg.transform.scale(self.heart, (50, 50))

        # self.image.set_colorkey(ORANGE)
        self.rect = self.image.get_rect()
        # self.base_player_image = self.image
        self.hit_rect = PLAYER_HIT_RECT
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.acc = vec(0,0)
        self.last_update = 0
        self.current_frame = 0  
        self.coins = 0  
        self.cofric = -0.1
        self.shoot = False
        self.shoot_cooldown = 0
        self.health = 100
        self.max_health = 100
        self.last_hit = 0
        self.coins = 500
        print('player instantiated')
        # print(self.vel)   

        #weapons
        self.damage = 25
        self.bullet_speed = 12
        self.shoot_rate = 20

        #health buy
        self.health_upgrade_cost = 300
        self.health_upgrade_amount = 10

        #damage buy
        self.damage_multiplier = 1.0
        self.damage_upgrade_cost = 600

        #speed buy
        self.speed_multiplier = 1.0
        self.speed_upgrade_cost = 500

        #bullet buy
        self.bullet_speed_multiplier = 1.0
        self.bullet_speed_upgrade_cost = 500


        #fire rate buy
        self.fire_rate_multiplier = 1.0
        self.fire_rate_upgrade_cost = 500


    #take damage which is 25 per hit
    def take_damage(self, zombie_dmg):
        #100 - 25
        self.health -= zombie_dmg
        

        if self.health < 0:
            print("Stop")

    # def can_take_damage(self, zombie_dmg):
    #     self.current_time = pg.time.get_ticks()
    #     if self.current_time - self.last_hit >= 1000:
    #             self.take_damage(zombie_dmg)

    #at first every hit would be 25 hits per the framrate
    #i kept that hit would be every second since it is at update
    #to make sure the player does not die instantly i make sure when the last hit was and add a cooldown
    def can_take_damage(self, zombie_dmg):
        current_time = pg.time.get_ticks()
        #if it has been 1 second allow another hit 
        if current_time - self.last_hit >= 1000:
            self.take_damage(zombie_dmg)
            self.last_hit = current_time            



    def player_rotation(self):
        #gets the position of mouse
        self.mouse_coords = pg.mouse.get_pos()
        #gets difference in x and y
        self.x_change_mouse_player = (self.mouse_coords[0] - WIDTH // 2)
        self.y_change_mouse_player = (self.mouse_coords[1] - HEIGHT // 2)
        #converts angle to degrees & atan uses x and y dist. into angles (used CS50 for the math and atan stuff)
        self.angle = math.degrees(math.atan2(self.y_change_mouse_player, self.x_change_mouse_player))
        #rotates image and -90 to correct difference between atan2() right facing
        self.image = pg.transform.rotate(self.base_player_image, -self.angle - 90)
        #keeps hitbox same
        self.rect = self.image.get_rect(center = self.hit_rect.center)
   
 
    def get_keys(self):
        # reset v to zero
        #listen for events specific to keys
        #change the velocity based on key presses

        # self.vel = vec(0,0)       
        # self.vx, self.vy = 0,0
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] or keys[pg.K_a]:
            self.acc.x = -PLAYER_ACC
            # self.vel.x = -PLAYER_SPEED
            # print("going left")
 
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            self.acc.x = PLAYER_ACC
            # self.vel.x = PLAYER_SPEED
 
        if keys[pg.K_UP] or keys[pg.K_w]:
            self.acc.y = -PLAYER_ACC
            # self.vel.y = -PLAYER_SPEED
 
        if keys[pg.K_DOWN] or keys[pg.K_s]:
            self.acc.y = PLAYER_ACC
            # self.vel.y = PLAYER_SPEED

        # left click & space = shoot 
        if pg.mouse.get_pressed() == (1, 0, 0) or keys[pg.K_SPACE]:
            self.is_shooting()
            self.shoot = True
        else:
            self.shoot = False

 
        #length checks whether if we have any acceleration input
        if self.acc.length() > 0:
            #makes acceleration vector exactly 1 while keeping its direction
            #prevents while moving diagnally to speed up
            self.acc = self.acc.normalize() * PLAYER_ACC
            

    def is_shooting(self):
        # update() also repeatedly decreasing cooldown
        if self.shoot_cooldown == 0:
            #this is what actually makes the guns stand out from each other
            #each bullet settings
            if self.game.weapon == "pistol":
                self.damage = 25
                self.bullet_speed = 12
                self.shoot_rate = 20

            elif self.game.weapon == "shotgun":
                self.damage = 12
                self.bullet_speed = 10
                self.shoot_rate = 50
                
            elif self.game.weapon == "rifle":
                self.damage = 15
                self.bullet_speed = 15
                self.shoot_rate = 7

            elif self.game.weapon == "sniper":
                self.damage = 125
                self.bullet_speed = 20
                self.shoot_rate = 70

            #similar to health
            self.damage = int(self.damage * self.damage_multiplier)
            #sets the cooldown for each weapon
            self.shoot_cooldown = max(1, int(self.shoot_rate / self.fire_rate_multiplier))

            #depending on the weapon
            #use that function to make each gun
            if self.game.weapon == "pistol":
                self.shoot_pistol()
            if self.game.weapon == "shotgun":
                self.shoot_shotgun()
            if self.game.weapon == "rifle":
                self.shoot_rifle()
            if self.game.weapon == "sniper":
                self.shoot_sniper()
    
# gets the ticks to refresh the image making animation
    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        # gets ticks for exactly 350 milliseconds

        #recenters my hitbox to player location
        self.hit_rect.center = self.pos
        self.rect.center = self.hit_rect.center
        
        if now - self.last_update > 350:
            self.last_update = now
            # self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
            bottom = self.rect.bottom
            # self.image = self.idle_frames[self.current_frame]
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
                            ]

    #     # x , y, width, height
    #     self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
    #                         self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
    #                         ]


    #spawn bullet pos stores player position
    #Bullet creates the bullet
    #angle tells where to shoot
    def shoot_pistol(self):
        spawn_bullet_pos = self.pos
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle)


    #5 different bullets
    #each one at different angle to do a different spread
    #Ai help with finding angle on each bullet    
    def shoot_shotgun(self):
        spawn_bullet_pos = self.pos
        #each bullet goes into > spread
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle - 15)
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle - 7)      
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle)
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle + 7)
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle + 15)

        #i learned that since my player is leaning toward the mouse,
        #if you subtract or add degrees you are able to change the angle on where the bullet goes
        #so if you do this multiple times you make a spread like a shotgun

    def shoot_rifle(self):
        spawn_bullet_pos = self.pos
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle)

    def shoot_sniper(self):
        spawn_bullet_pos = self.pos
        Bullet(self.game, spawn_bullet_pos[0], spawn_bullet_pos[1], self.angle)


    
    def update(self):
        self.acc = vec(0,0)
        self.get_keys()

        #if player current displayed weapon is different from weapon they have equipped
        #change sprite
        # != not equal to
        #game weapon is equipped weapon
        if self.current_weapon != self.game.weapon:
            self.current_weapon = self.game.weapon
            #updates stored weapon
            self.base_player_image = pg.transform.scale(self.player_images[self.current_weapon], (96, 72))
        # self.animate()
        self.player_rotation()
        # print(self.rect.center)
        self.acc.x += self.vel.x * PLAYER_FRIC
        self.acc.y += self.vel.y * PLAYER_FRIC
        self.vel += self.acc
        #self vel length checks movement speed
        max_speed = PLAYER_SPEED * self.speed_multiplier

        #player speed * multipler calculates max speed
        if self.vel.length() > max_speed:
            self.vel = self.vel.normalize() * max_speed

        self.rect.center = self.pos
        # self.pos += self.vel + 0.5 * self.acc
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        if hits:
            for i in range(25):
                Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.coins += 1
            self.game.pickup_snd.play()
            self.game.score += 1
        # self.animate()
        self.rect.center = self.pos
        # self.pos += self.vel + 0.5 * self.acc
        self.pos += self.vel* self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center
        #shoot cooldown reducing
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        
class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface(((TILESIZE, TILESIZE)), pg.SRCALPHA)
        self.image.fill((0, 0, 0, 0,))
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        # print("wall initialized...")
        # print(self.rect.x)
        # print(self.rect.y)
        self.last_update = 0
        self.current_frame = 0    

class Bullet(Sprite):
    def __init__(self, game, x, y, angle):
        self.groups = game.all_sprites, game.all_bullets
        Sprite.__init__(self, self.groups)
        #connects game to bulelt
        self.game = game
        #the angle the player is already rotating at
        self.angle = angle
        #image 
        self.image = pg.image.load(path.join(self.game.img_dir, "bullet.png")).convert_alpha()
        #same issue w/ player rotation just subtract the angle by -90 
        #-90 to offset the image 
        self.image = pg.transform.rotozoom(self.image, -self.angle - 90, BULLET_SCALE)
        #rectangle around image
        self.rect = self.image.get_rect()
        #center of bullet
        self.rect.center = (x, y)
        #x & y positions
        self.x = x
        self.y = y

        #copies damage
        self.damage = self.game.player.damage
        #copies speed from player class
        self.speed = self.game.player.bullet_speed * self.game.player.bullet_speed_multiplier
        #youtube for the math

    
        #the (2*math.pi/360)) is to turn the angles into Radians
          
        #angle_rad = self.angle * (2 * math.pi / 360) ***original math from youtube
        #math did not work and found simplier way to turn into radians
        #pg expects it in radians
        angle_rad = math.radians(self.angle)

        #where to move horizontal velocity
        self.x_vel = math.cos(angle_rad) * self.speed
        #where to move vertical velocity
        self.y_vel = math.sin(angle_rad) * self.speed

    def bullet_movement(self):
        #actually shoots the bullets by adding the value of x & y
        #each second it is adding value to move
        self.x += self.x_vel
        self.y += self.y_vel


        #constantly updating the center to draw image
        #integer bc pg uses whole pixel coordinates
        self.rect.center = (int(self.x), int(self.y))

    #checks if the bullet is colliding with mob
    def check_collision(self):
        hits = pg.sprite.spritecollide(self, self.game.all_mobs, False)
        if hits:
            #for loop for taking damage
            for hit in hits:
                #google ai for searching this code
                #min collects the lowest value which in this case is the damage and not the remaining health
                #min makes sure I dont count extra damage i did
                self.game.damage_dealt += min(self.damage, hit.health)
                hit.take_damage(self.damage)
                self.kill()
                self.game.player.coins += 15
                break




    def update(self):
        # calls the function
        self.bullet_movement()
        self.check_collision()

class Camera:
    def __init__(self, game):
        #initalizes camera
        self.game = game
        self.offset = pg.math.Vector2()

    def custom_draw(self):
        #make the camera follow the player by calculating how far camera moved
        #also relative to world
        #followed Youtube video that covered this in a identical game
        #https://www.youtube.com/watch?v=IhJCpya_FW8&t=761s
        # 1:00 - 7:10
        self.offset.x = self.game.player.rect.centerx - WIDTH // 2
        self.offset.y = self.game.player.rect.centery - HEIGHT // 2

        #draw every sprite using the camera offset
        for sprite in self.game.all_sprites:
            #calculate screen pos without changing sprite.rect
            offset_pos = sprite.rect.topleft - self.offset
            #draw sprite at camera adjusted pos
            self.game.screen.blit(sprite.image, offset_pos)


            
            #this is my damage ticks and healthbar
            #placed in camera bc if I were to draw them normally the mob would be over it
            #since using self.game.all_sprites does all sprites, this makes sure its only Mob
            if isinstance(sprite, Mob):
                #checks if there is damage stored
                if sprite.damage_image is not None:
                    #draws healthbar onto mob
                    pg.draw.rect(self.game.screen, "Red", (offset_pos.x + sprite.rect.width / 12, offset_pos.y + sprite.rect.height / 1 , HEALTHBAR_WIDTH, HEALTHBAR_HEIGHT))
                    #multiples healthbar width by a fraction to display the remaining health in any format width
                    pg.draw.rect(self.game.screen, "GREEN", (offset_pos.x + sprite.rect.width / 12, offset_pos.y + sprite.rect.height / 1 , HEALTHBAR_WIDTH * (sprite.health / sprite.max_health) , HEALTHBAR_HEIGHT))
                    self.game.screen.blit(sprite.damage_image, (offset_pos.x, offset_pos.y - 20))
                    # if 500ms stop damage text
                if pg.time.get_ticks() - sprite.damage_time >= 500:
                    sprite.damage_image = None



                          
class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180), randint(-180,180))
        self.pos = vec(x, y)
        self.speed = 5
        self.countdown = Timer()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        # print(self.rect.x)
        # print(self.rect.y)
        # print(str(len(self.game.all_particles)))
        
    def update(self):
        # countdown ticking
        # self.countdown.ticking()
        # print(self.countdown.get_delta())
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.get_delta() > 2:
            self.kill()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y




class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)     
        self.image = pg.Surface((TILESIZE, TILESIZE))
        pg.draw.circle(self.image, (YELLOW), (16, 16), 16)
        self.rect = self.image.get_rect()
        self.image.set_colorkey(BLACK)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        # changes x and y position 
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        print("Coin initialized...")
        # print(self.rect.x)
        # print(self.rect.y)
        self.last_update = 0
        self.current_frame = 0    
    def update(self):
        pass


      

# Mob sprite
class Mob(Sprite):        
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "zombie_walk.png"))
        self.load_images()
        # self.image = pg.Surface((46, 72))
        self.image = pg.image.load(path.join(self.game.img_dir, "zombie_walk.png")).convert_alpha()
        self.image.set_colorkey(BLACK)
        # self.image = self.spritesheet.get_image(0,0, 46, 72)
        self.image = self.run_frames[0]
        # self.image = pg.transform.smoothscale(self.image, (200, 312))
        self.rect = self.image.get_rect()

        # self.speed = 1
        # self.vx, self.vy = 100,0
        # # self.speed = 100
        #random speed
        self.speed = randint(70, 150)

        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        self.hit_rect = MOB_HIT_RECT.copy()
        #ai debug
        self.health = game.zombie_health
        self.max_health = game.zombie_health
        self.damage_image = None
        self.damage_time = 0
        self.zombie_dmg = ZOMBIE_DMG
        
        # print("mob initialized...")
        # print("Mobs = 1")
        # print(self.rect.x)
        # print(self.rect.y)
         
   #take damage function 
    def take_damage(self, damage):
        # 100 - 25
        self.health -= damage
        #if 0 kill player
        #font
        self.font = pg.font.Font(None, 32)
        self.damage_text = f"-{damage}"
        self.damage_image = self.font.render(self.damage_text, True, "red")
        #resets time
        self.damage_time = pg.time.get_ticks()

        #if health is 0 kills mob
        if self.health <= 0:
            self.kill()
            #these stats are just for at the end of game screen
            self.game.zombies_alive -= 1
            self.game.zombies_killed += 1

    # def can_take_damage(self, zombie_dmg):
    #     self.current_time = pg.time.get_ticks()
    #     if self.current_time - self.last_hit >= 1000:
    #         self.take_damage(zombie_dmg)
            

        

    def avoid_mobs(self):
        #cs50 note
        # Zombie A detects Zombie B nearby
        # Zombie A calculates the direction away from Zombie B
        # Zombie A adjusts its movement to move away
        # Both zombies do this so they naturally spread apart

        #checks every mob instead of just like 1 or 2
        for mob in self.game.all_mobs:
            #checks if its itself
            if mob != self:
                #calculates how far away other zombie is
                distance = self.pos.distance_to(mob.pos)
                if distance < 40:
                    # print("Zombie nearby!")
                    direction = self.pos - mob.pos
                    #makes vector length = to 1 keeping same direction
                    # if b/c it would normalize 0
                    # ai debug
                    if direction.length() > 0:
                        direction = direction.normalize()
                    self.vel += direction * SEPARATION_FORCE

            #noticed a bug before release
            #similar to how player changed velocity while moving diagnally and copy pasted code
            #zombie velocity vector being checked if its moving

            if self.vel.length() > self.speed:
                self.vel = self.vel.normalize() * self.speed

            #corrects diagnal movement and sepearation forces from moving in unpredictable ways

    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(ZOMBIE_WIDTH, ZOMBIE_HEIGHT, ZOMBIE_WIDTH, ZOMBIE_HEIGHT),
                                self.spritesheet.get_image(0, 0, ZOMBIE_WIDTH, ZOMBIE_SP_HEIGHT)
                                ]
            self.run_frames = [self.spritesheet.get_image(0,0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(200, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(400, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(600, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(800, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(1000, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(1200, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(1400, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(1600, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT),
                                self.spritesheet.get_image(1800, 0, ZOMBIE_SP_WIDTH, ZOMBIE_SP_HEIGHT)
                                ] 
            #resizing using ai
            #learned this is a list comprehension
            #this resizes each zombie frame through frame
            self.run_frames = [pg.transform.smoothscale(image, (ZOMBIE_WIDTH, ZOMBIE_HEIGHT))
                                for image in self.run_frames]
                                                                                
    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.image.set_colorkey(BLACK)
                    self.rect.bottom = bottom
            # added right or left walking animation
            elif self.dir == "right" or self.dir == "left":
                # copy and pasted top code
                if now - self.last_update > 100:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                    center = self.rect.center
                    self.image = self.run_frames[self.current_frame]
                    self.image.set_colorkey(BLACK)
                    # self.rect = self.image.get_rect()
                    self.rect.center = center
                    pass



    # used auto complete by creating a chase method using pos vectors and obj as a parameter 
    #ai prompt for debugging accel
    #min prevents positive velocity from exceeding self.speed
    #max() prevents negative velocity         
    def chase(self, obj):
        #instead of zombie immediately chasing at full speed
        #this gradually builds up aka acceleration
        #every time chase is called in update 5 is being added
        #min is used bc it selects the smaller two numbers to prevent over max speed
        if self.pos.x < obj.pos.x:
            self.vel.x = min(self.vel.x + 5, self.speed)
            self.dir = "right"
        elif self.pos.x > obj.pos.x:
            #ai prompt for debugging acceleration
            #same thing for max prevents velocity smaller than -100
            self.vel.x = max(self.vel.x - 5, -self.speed)
            self.dir = "left"
        else:
            self.vel.x = 0

        if self.pos.y < obj.pos.y:
            self.vel.y = min(self.vel.y + 5, self.speed)
        elif self.pos.y > obj.pos.y:
            self.vel.y = max(self.vel.y - 5, -self.speed)
        #chases player and accel by 5 to target
        #my separation code from earlier also is preventing them to overlap
    
        else:
            self.vel.y = 0
    
    def update(self):
        if self.hit_rect.colliderect(self.game.player.hit_rect):
            self.game.player.can_take_damage(self.zombie_dmg)
        
        self.animate()
        if self.game.player:
            self.chase(self.game.player)
            self.avoid_mobs()
            self.rect.center = self.pos
            self.pos += self.vel * self.game.dt
            self.hit_rect.centerx = self.pos.x
            collide_with_walls(self, self.game.all_walls, 'x')
            self.hit_rect.centery = self.pos.y
            collide_with_walls(self, self.game.all_walls, 'y')
            self.rect.center = self.hit_rect.center
        

