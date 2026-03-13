
import pygame
import random

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1000, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("KRIH ARCADE SHOOTER")

clock = pygame.time.Clock()

WHITE = (255,255,255)
BLACK = (20,20,20)
RED = (255,70,70)
BLUE = (40,140,255)

font = pygame.font.SysFont("Arial",28)
big_font = pygame.font.SysFont("Arial",60)

pygame.mouse.set_visible(False)

# ---------- SAFE SOUND LOADER ----------
def load_sound(file):
    try:
        return pygame.mixer.Sound(file)
    except:
        print(f"Sound {file} not found")
        return None

# ---------- LOAD ASSETS ----------
try:
    background = pygame.image.load("bg.jpg")
    background = pygame.transform.scale(background,(WIDTH,HEIGHT))
except:
    background = pygame.Surface((WIDTH,HEIGHT))
    background.fill((40,40,60))

target_img = pygame.image.load("krih.png").convert_alpha()
target_img = pygame.transform.scale(target_img,(80,80))

shoot_sound = load_sound("shoot.mp3")
hit_sound = load_sound("hit.mp3")
miss_sound = load_sound("miss.mp3")

score = 0
combo = 0
particles = []

message = ""
message_timer = 0

game_time = 30
start_ticks = pygame.time.get_ticks()

# ---------- TARGET CLASS ----------
class Target:

    def __init__(self):
        self.x = random.randint(50,900)
        self.y = random.randint(80,500)

        self.speed_x = random.choice([-4,-3,3,4])
        self.speed_y = random.choice([-4,-3,3,4])

        self.size = 90

    def move(self):

        self.x += self.speed_x
        self.y += self.speed_y

        if self.x <= 0 or self.x >= WIDTH-self.size:
            self.speed_x *= -1

        if self.y <= 60 or self.y >= HEIGHT-self.size:
            self.speed_y *= -1

    def draw(self):

        pygame.draw.rect(screen,RED,(self.x,self.y,self.size,self.size),3)
        screen.blit(target_img,(self.x+5,self.y+5))

    def rect(self):
        return pygame.Rect(self.x,self.y,self.size,self.size)

targets = [Target() for _ in range(3)]

running = True

# ---------- GAME LOOP ----------
while running:

    seconds = (pygame.time.get_ticks() - start_ticks)/1000
    remaining = max(0,int(game_time - seconds))

    screen.blit(background,(0,0))

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and remaining > 0:

            if shoot_sound:
                shoot_sound.play()

            mouse = pygame.mouse.get_pos()
            hit = False

            for t in targets:

                if t.rect().collidepoint(mouse):

                    score += 10 + combo*2
                    combo += 1
                    hit = True

                    if hit_sound:
                        hit_sound.play()

                    message = "Nice shot! Evil KRIH eliminated."
                    message_timer = 90

                    for i in range(15):
                        particles.append([
                            mouse[0],
                            mouse[1],
                            random.randint(-5,5),
                            random.randint(-5,5)
                        ])

                    targets.remove(t)
                    targets.append(Target())
                    break

            if not hit:

                combo = 0

                if miss_sound:
                    miss_sound.play()

                message = "You missed! KRIH might steal someone else's food!"
                message_timer = 90

    # MOVE TARGETS
    if remaining > 0:
        for t in targets:
            t.move()
            t.draw()

    # PARTICLES
    for p in particles[:]:

        p[0] += p[2]
        p[1] += p[3]

        pygame.draw.circle(screen,RED,(int(p[0]),int(p[1])),3)

        if p[0] < 0 or p[0] > WIDTH or p[1] < 0 or p[1] > HEIGHT:
            particles.remove(p)

    # UI PANEL
    pygame.draw.rect(screen,(30,30,30),(0,0,WIDTH,60))
    pygame.draw.line(screen,(0,200,255),(0,60),(WIDTH,60),3)

    score_text = font.render(f"Score: {score}",True,WHITE)
    combo_text = font.render(f"Combo: {combo}",True,WHITE)
    time_text = font.render(f"Time: {remaining}",True,WHITE)

    screen.blit(score_text,(20,15))
    screen.blit(combo_text,(200,15))
    screen.blit(time_text,(400,15))

    # MESSAGE
    if message_timer > 0:

        msg = font.render(message, True, WHITE)
        screen.blit(msg,(WIDTH//2 - msg.get_width()//2, HEIGHT-40))
        message_timer -= 1

    # CROSSHAIR
    mx,my = pygame.mouse.get_pos()

    pygame.draw.circle(screen,(0,255,255),(mx,my),18,2)
    pygame.draw.circle(screen,(255,255,255),(mx,my),6,1)

    pygame.draw.line(screen,(0,255,255),(mx-20,my),(mx+20,my),2)
    pygame.draw.line(screen,(0,255,255),(mx,my-20),(mx,my+20),2)

    # GAME OVER
    if remaining == 0:

        over = big_font.render("MISSION COMPLETE", True, WHITE)
        final = font.render("Yeahh! You killed all evil KRIHs.", True, WHITE)
        score_msg = font.render(f"Final Score: {score}", True, WHITE)

        screen.blit(over,(330,250))
        screen.blit(final,(330,330))
        screen.blit(score_msg,(420,380))

    pygame.display.update()
    clock.tick(60)

pygame.quit()