import pygame
import random

# --- CONFIGURATION ---
WIDTH, HEIGHT = 800, 800
ROAD_WIDTH = 200
LANE_WIDTH = ROAD_WIDTH // 2
FPS = 60

# Couleurs
GRAY = (40, 40, 40)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
ORANGE = (255, 165, 0)
BLUE_LIGHT = (50, 100, 255)

class Car:
    def __init__(self, x, y, direction, images, is_ambulance=False):
        self.x = x
        self.y = y
        self.dir = direction  
        self.is_ambulance = is_ambulance
        self.wait_time = 0
        self.is_stopped = False
        
        # Sélection de l'image réelle
        if self.is_ambulance:
            self.original_image = images['ambulance']
            self.speed = 6
        else:
            self.original_image = random.choice(images['cars'])
            self.speed = 4

        # --- ROTATION DES IMAGES RÉELLES ---
        # On part du principe que l'image de base pointe vers le HAUT (N)
        if self.dir == "S": # Vers le bas
            self.image = pygame.transform.rotate(self.original_image, 180)
        elif self.dir == "N": # Vers le haut
            self.image = self.original_image 
        elif self.dir == "E": # Vers la droite
            self.image = pygame.transform.rotate(self.original_image, -90)
        elif self.dir == "W": # Vers la gauche
            self.image = pygame.transform.rotate(self.original_image, 90)

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))
        
        if self.is_ambulance:
            # Gyrophare dynamique pour le style "réel"
            light_color = BLUE_LIGHT if pygame.time.get_ticks() % 400 < 200 else RED
            pygame.draw.circle(screen, light_color, (int(self.x + 15), int(self.y + 25)), 6)

    def move(self, lights):
        stop = False
        # Détection précise des lignes d'arrêt (basée sur ton code)
        if self.dir == "S" and lights["S"] != GREEN and 250 < self.y < 280: stop = True
        elif self.dir == "N" and lights["N"] != GREEN and 520 > self.y > 490: stop = True
        elif self.dir == "E" and lights["E"] != GREEN and 250 < self.x < 280: stop = True
        elif self.dir == "W" and lights["W"] != GREEN and 520 > self.x > 490: stop = True

        if stop:
            self.speed = 0
            self.is_stopped = True
            self.wait_time += 1
        else:
            self.speed = 6 if self.is_ambulance else 4
            self.is_stopped = False
            if self.dir == "S": self.y += self.speed
            if self.dir == "N": self.y -= self.speed
            if self.dir == "E": self.x += self.speed
            if self.dir == "W": self.x -= self.speed

def evaluate_traffic(cars):
    """ Logique IA pour décider du passage au vert """
    stats = {"N": {"count": 0, "wait": 0, "amb": False}, "S": {"count": 0, "wait": 0, "amb": False},
             "E": {"count": 0, "wait": 0, "amb": False}, "W": {"count": 0, "wait": 0, "amb": False}}
    
    for car in cars:
        if (car.dir == "S" and car.y < 300) or (car.dir == "N" and car.y > 500) or \
           (car.dir == "E" and car.x < 300) or (car.dir == "W" and car.x > 500):
            d = car.dir
            stats[d]["count"] += 1
            stats[d]["wait"] += car.wait_time
            if car.is_ambulance: stats[d]["amb"] = True
                
    for d in ["N", "S", "E", "W"]:
        if stats[d]["amb"]: return d, 180 
            
    best_dir, max_prio = None, -1
    for d in ["N", "S", "E", "W"]:
        prio = (stats[d]["count"] * 10) + (stats[d]["wait"] / 60)
        if prio > max_prio: max_prio, best_dir = prio, d
                
    if best_dir is None: best_dir = random.choice(["N", "S", "E", "W"])
    return best_dir, max(60, min(400, stats[best_dir]["count"] * 30))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Smart Traffic Simulation - Real Sprites")
    font = pygame.font.SysFont("Arial", 20, bold=True)
    clock = pygame.time.Clock()

    # --- CHARGEMENT DES IMAGES (SPRITES) ---
    try:
        img_car1 = pygame.image.load("car_red.png").convert_alpha()
        img_car2 = pygame.image.load("car_blue.png").convert_alpha()
        img_amb = pygame.image.load("ambulance.png").convert_alpha()
        
        images = {
            'cars': [pygame.transform.scale(img_car1, (30, 50)), 
                     pygame.transform.scale(img_car2, (30, 50))],
            'ambulance': pygame.transform.scale(img_amb, (35, 55))
        }
    except:
        # Fallback au cas où les images manquent pour ne pas crash
        fallback = pygame.Surface((30, 50)); fallback.fill(WHITE)
        images = {'cars': [fallback], 'ambulance': fallback}

    cars = []
    lights = {"N": RED, "S": RED, "E": RED, "W": RED}
    active_dir, light_state, phase_timer, green_duration = "S", "GREEN", 0, 100
    lights[active_dir] = GREEN

    running = True
    while running:
        screen.fill((34, 139, 34)) # Herbe
        
        # Route
        pygame.draw.rect(screen, GRAY, (WIDTH//2 - 100, 0, 200, HEIGHT))
        pygame.draw.rect(screen, GRAY, (0, HEIGHT//2 - 100, WIDTH, 200))
        pygame.draw.line(screen, YELLOW, (WIDTH//2, 0), (WIDTH//2, HEIGHT), 3)
        pygame.draw.line(screen, YELLOW, (0, HEIGHT//2), (WIDTH, HEIGHT//2), 3)

        # --- MACHINE A ETATS ---
        phase_timer += 1
        if light_state == "GREEN" and phase_timer >= green_duration:
            light_state, lights[active_dir], phase_timer = "ORANGE", ORANGE, 0
        elif light_state == "ORANGE" and phase_timer >= 50:
            light_state, lights[active_dir], phase_timer = "ALL_RED", RED, 0
        elif light_state == "ALL_RED" and phase_timer >= 30:
            active_dir, green_duration = evaluate_traffic(cars)
            light_state, lights[active_dir], phase_timer = "GREEN", GREEN, 0

        # Dessin des feux
        pos_f = {"S": (270, 250), "N": (530, 550), "E": (250, 530), "W": (550, 270)}
        for d, p in pos_f.items():
            pygame.draw.circle(screen, lights[d], p, 15)

        # --- GÉNÉRATION ---
        if random.random() < 0.04:
            sp = random.choice(["N", "S", "E", "W"])
            is_a = random.random() < 0.05
            if sp == "S": cars.append(Car(WIDTH//2 - 45, -50, "S", images, is_a))
            if sp == "N": cars.append(Car(WIDTH//2 + 15, HEIGHT + 50, "N", images, is_a))
            if sp == "E": cars.append(Car(-50, HEIGHT//2 + 15, "E", images, is_a))
            if sp == "W": cars.append(Car(WIDTH + 50, HEIGHT//2 - 45, "W", images, is_a))

        # Update & Draw
        for car in cars[:]:
            car.move(lights)
            car.draw(screen)
            if car.x < -100 or car.x > WIDTH+100 or car.y < -100 or car.y > HEIGHT+100:
                cars.remove(car)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False

        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()

if __name__ == "__main__":
    main()