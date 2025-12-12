import pygame
import random
import sys
import math

BROWN = (40, 30, 20)
DARKBROWN = (70, 50, 35)

TEAM1 = (255, 0, 0)
TEAM2 = (0, 200, 0)
TEAM3 = (0, 0, 255)

class Ant(pygame.sprite.Sprite):
    def __init__(self, posx, posy, age=0, size=1, team=0):
        super().__init__()
        self.team = team
        self.posx = posx
        self.posy = posy
        self.age = age
        self.size = size
        
        if self.team == 0:
            color = TEAM1
        elif self.team == 1:
            color = TEAM2
        elif self.team == 2:
            color = TEAM3
        else:
            color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
            
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft=(posx, posy))

    def check_age_and_grow(self):
        old_size = self.size
        if self.size < 5 and self.age >= 100000:
            self.size = 5
        elif self.size < 4 and self.age >= 50000:
            self.size = 4
        elif self.size < 3 and self.age >= 10000:
            self.size = 3
        elif self.size < 2 and self.age >= 5000:
            self.size = 2
        
        if self.size != old_size:
            current_pos = self.rect.topleft
            if self.team == 0:
                color = TEAM1
            elif self.team == 1:
                color = TEAM2
            elif self.team == 2:
                color = TEAM3
            else:
                color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
            self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            self.image.fill(color)
            self.rect = self.image.get_rect(topleft=current_pos)

    def move(self, screen_width, screen_height, all_ants):
        min_distance_sq = float('inf')
        nearest_enemy = None

        for other_ant in all_ants:
            if other_ant != self and other_ant.team != self.team:
                dx = other_ant.rect.centerx - self.rect.centerx
                dy = other_ant.rect.centery - self.rect.centery
                distance_sq = dx*dx + dy*dy

                if distance_sq < min_distance_sq:
                    min_distance_sq = distance_sq
                    nearest_enemy = other_ant

        if nearest_enemy is None:
            self.age += 1
            return

        dx = nearest_enemy.rect.centerx - self.rect.centerx
        dy = nearest_enemy.rect.centery - self.rect.centery
        dist = math.sqrt(dy*dy+dx*dx)

        if dist == 0:
            self.age += 1
            return

        base_bias_strength = 750 / (dist*dist + 1500)

        randx = random.random()
        bias_component_x = base_bias_strength * (abs(dx) / dist)

        if dx < 0:
            randx = randx - bias_component_x
        elif dx > 0:
            randx = randx + bias_component_x

        if randx > 0.5:
            self.rect.x = min(screen_width,max(0,self.rect.x + random.randint(1, max(1,int(self.size/2)))))
        elif randx < 0.5:
            self.rect.x = min(screen_width,max(0,self.rect.x - random.randint(1, max(1,int(self.size/2)))))

        randy = random.random()
        bias_component_y = base_bias_strength * (abs(dy) / dist)

        if dy < 0:
            randy = randy - bias_component_y
        elif dy > 0:
            randy = randy + bias_component_y

        if randy > 0.5:
            self.rect.y = min(screen_height,max(0,self.rect.y + random.randint(1, max(1,int(self.size/2)))))
        elif randy < 0.5:
            self.rect.y = min(screen_height,max(0,self.rect.y - random.randint(1, max(1,int(self.size/2)))))

        self.age += 1

class Food(pygame.sprite.Sprite):
    def __init__(self, posx, posy):
        super().__init__()
        self.posx = posx
        self.posy = posy
        self.eaten = False
        self.color = (255, 255, 0)
        
        self.image = pygame.Surface((1, 1))
        self.image.fill(self.color)
        self.rect = self.image.get_rect(topleft=(posx, posy))

def setup():
    pygame.init()
    infoObject = pygame.display.Info()
    screen_width = infoObject.current_w
    screen_height = infoObject.current_h
    screen = pygame.display.set_mode((screen_width, screen_height), pygame.FULLSCREEN)
    pygame.display.set_caption("Fullscreen Brown Background")
    clock = pygame.time.Clock()
    FPS = 60000

    all_ants = pygame.sprite.Group()
    all_food = pygame.sprite.Group()
    
    for _ in range(1000):
        food = Food(random.randint(0, screen_width - 1), random.randint(0, screen_height - 1))
        all_food.add(food)

    for i in range(3):
        colx = random.randint(0, screen_width - 1)
        coly = random.randint(0, screen_height - 1)
        for _ in range(3):
            ant = Ant(colx, coly, team=i)
            all_ants.add(ant)

    path_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    path_surface.fill((0, 0, 0, 0))

    ui_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    pygame.font.init()
    font = pygame.font.SysFont('Arial', 24)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        screen.fill(BROWN)
        screen.blit(path_surface, (0, 0))

        for ant in all_ants:
            ant.check_age_and_grow()
            ant.move(screen_width, screen_height, all_ants)
            pygame.draw.circle(path_surface, DARKBROWN, ant.rect.center, ant.size)

        temp_ants_for_collision = all_ants.copy()
        killed_ants_in_frame = pygame.sprite.Group()

        for ant in all_ants:
            temp_ants_for_collision.remove(ant)
            
            collided_enemies = pygame.sprite.spritecollide(ant, temp_ants_for_collision, False)
            
            for enemyant in collided_enemies:
                if enemyant.team != ant.team:            
                    if random.random()+((ant.size-enemyant.size)/10) > 0.5:
                        ant.age = ant.age+1000*enemyant.age
                        killed_ants_in_frame.add(enemyant)
                    else:
                        enemyant.age = enemyant.age+1000*ant.age
                        killed_ants_in_frame.add(ant)
            
            eaten_food_items = pygame.sprite.spritecollide(ant, all_food, True)
            for food in eaten_food_items:
                ant.age += 1000
                all_ants.add(Ant(ant.rect.x, ant.rect.y, team=ant.team))

        for dead_ant in killed_ants_in_frame:
            dead_ant.kill()

        all_food.draw(screen)
        all_ants.draw(screen)

        ui_surface.fill((0, 0, 0, 0))

        ant_counts = {0: 0, 1: 0, 2: 0}
        for ant in all_ants:
            if ant.team in ant_counts:
                ant_counts[ant.team] += 1

        total_ants = len(all_ants)

        text_total_ants = font.render(f"Total Ants: {total_ants}", True, "WHITE")
        ui_surface.blit(text_total_ants, (10, 10))

        text_team1 = font.render(f"Team 1: {ant_counts[0]}", True, TEAM1)
        ui_surface.blit(text_team1, (10, 40))

        text_team2 = font.render(f"Team 2: {ant_counts[1]}", True, TEAM2)
        ui_surface.blit(text_team2, (10, 70))

        text_team3 = font.render(f"Team 3: {ant_counts[2]}", True, TEAM3)
        ui_surface.blit(text_team3, (10, 100))

        fps_text = font.render(f"FPS: {int(clock.get_fps())}", True, "WHITE")
        ui_surface.blit(fps_text, (screen_width - fps_text.get_width() - 10, 10))
        
        screen.blit(ui_surface, (0, 0))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    setup()