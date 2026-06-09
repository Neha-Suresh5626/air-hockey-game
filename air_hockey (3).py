import pygame as pg
import sys

# DEFINING CONSTANTS

# 1. SIZES AND DIMENSIONS
SIZE = WIDTH, HEIGHT = 1280, 720
RINK_HEIGHT, RINK_WIDTH = HEIGHT, WIDTH
GOAL_HEIGHT, GOAL_WIDTH = 160, 12
GOAL_CENTER = (RINK_HEIGHT - GOAL_HEIGHT) // 2
left_half = pg.Rect(0, 0, RINK_WIDTH/2, RINK_HEIGHT)
right_half = pg.Rect(RINK_WIDTH/2, 0, RINK_WIDTH/2, RINK_HEIGHT)

# 2. CONSTANTS AND OBJECT PROPERTIES
PUCK_RADIUS = 18
PADDLE_SIDE = 50
WIN_SCORE = 3
PADDLE_SPEED = 10

# 3. COLORS
RINK_COLOR = (180, 220, 255)
LINE_COLOR = (0, 0, 0)
GOAL_COLOR = (200, 50, 50)
PUCK_COLOR = (220, 40, 40)
PADDLE_COLOR = (0, 0, 200)
SCORE_COLOR = (0, 0, 0)

# 4. FONTS
pg.font.init()
score_font = pg.font.SysFont("SF Pro Display", 40)
splash_font = pg.font.SysFont("SF Pro Display", 90)
menu_font = pg.font.SysFont("SF Pro Display", 70)

class Button:
  def __init__(self, text, x, y, width, height):
    self.rect = pg.Rect(x, y, width, height)
    self.text = text
    self.color = (70,130,180)
    self.hover = (100,160,220)

  def draw(self, screen):
    mouse = pg.mouse.get_pos()
    if self.rect.collidepoint(mouse): pg.draw.rect(screen, self.hover, self.rect)
    else: pg.draw.rect(screen, self.color, self.rect)

    text_surface = score_font.render(self.text, True, (255,255,255))
    screen.blit(text_surface, (self.rect.centerx - text_surface.get_width()//2, self.rect.centery - text_surface.get_height()//2))

  def clicked(self, event):
    if event.type == pg.MOUSEBUTTONDOWN:
      if self.rect.collidepoint(event.pos):
        return True
    return False


class Paddle(pg.sprite.Sprite):
  def __init__(self, x, y, keys, half):
    pg.sprite.Sprite.__init__(self)
    self.image = pg.Surface((PADDLE_SIDE, PADDLE_SIDE), pg.SRCALPHA)
    pg.draw.rect(self.image, PADDLE_COLOR, (0, 0, PADDLE_SIDE, PADDLE_SIDE))
    self.rect = self.image.get_rect(center=(x,y))
    self.keys = keys
    self.half = half
    self.vel_x = self.vel_y = 0

  def update(self, pressed):
    prev_x = self.rect.centerx
    prev_y = self.rect.centery

    if pressed[self.keys["up"]]: self.rect.y    -= PADDLE_SPEED
    if pressed[self.keys["down"]]: self.rect.y  += PADDLE_SPEED
    if pressed[self.keys["left"]]: self.rect.x  -= PADDLE_SPEED
    if pressed[self.keys["right"]]: self.rect.x += PADDLE_SPEED

    self.vel_x = self.rect.centerx - prev_x
    self.vel_y = self.rect.centery - prev_y

class Puck(pg.sprite.Sprite):
    def __init__(self):
        pg.sprite.Sprite.__init__(self)

        self.image = pg.Surface((PUCK_RADIUS*2,PUCK_RADIUS*2), pg.SRCALPHA)
        pg.draw.circle(self.image, PUCK_COLOR, (PUCK_RADIUS,PUCK_RADIUS), PUCK_RADIUS)

        self.rect = self.image.get_rect(center=(WIDTH/2, HEIGHT/2))

        self.x = WIDTH//2
        self.y = HEIGHT//2
        self.vel_x = 8
        self.vel_y = 3

    def reset(self, direction):
        self.x, self.y = WIDTH//2, HEIGHT//2
        self.vel_x, self.vel_y = 8*direction, 3
        self.rect.center = (self.x, self.y)

    def update(self, p1, p2):
        self.x += self.vel_x
        self.y += self.vel_y

        if self.y - PUCK_RADIUS < 0:
            self.y = PUCK_RADIUS
            self.vel_y = abs(self.vel_y)

        if self.y + PUCK_RADIUS > RINK_HEIGHT:
            self.y = RINK_HEIGHT - PUCK_RADIUS
            self.vel_y = -abs(self.vel_y)

        GOAL = GOAL_CENTER <= self.y <= GOAL_HEIGHT + GOAL_CENTER
        if self.x - PUCK_RADIUS < 0 and not GOAL:
            self.x = PUCK_RADIUS
            self.vel_x = abs(self.vel_x)

        if self.x + PUCK_RADIUS > RINK_WIDTH and not GOAL:
            self.x = RINK_WIDTH - PUCK_RADIUS
            self.vel_x = -abs(self.vel_x)

        if p1.rect.colliderect(self.rect):
            self.x += self.vel_x
            self.vel_x = abs(self.vel_x) + p1.vel_x
            # self.vel_x *= 1.05

        if p2.rect.colliderect(self.rect):
            self.x += self.vel_x
            self.vel_x = -abs(self.vel_x) + p2.vel_x
            # self.vel_x *= 1.05

        self.rect.center = (int(self.x), int(self.y))

    def goal_status(self):
        GOAL = GOAL_CENTER <= self.y <= GOAL_HEIGHT + GOAL_CENTER
        if self.x - PUCK_RADIUS < 0 and GOAL:          return "LEFT"
        if self.x + PUCK_RADIUS > RINK_WIDTH and GOAL: return "RIGHT"


def draw_rink(screen):
  screen.fill(RINK_COLOR)
  pg.draw.rect(screen, LINE_COLOR, (0,0,WIDTH,HEIGHT), 6)
  pg.draw.line(screen, LINE_COLOR, (WIDTH//2,0), (WIDTH//2,HEIGHT), 4)
  pg.draw.circle(screen, LINE_COLOR, (WIDTH//2,HEIGHT//2), 100, 4)
  pg.draw.rect(screen, GOAL_COLOR, (0,GOAL_CENTER,GOAL_WIDTH,GOAL_HEIGHT))
  pg.draw.rect(screen, GOAL_COLOR, (WIDTH-GOAL_WIDTH,GOAL_CENTER,GOAL_WIDTH,GOAL_HEIGHT))

def draw_score(screen, s1, s2):
  t1 = score_font.render(f"P1: {s1}", True, SCORE_COLOR)
  t2 = score_font.render(f"P2: {s2}", True, SCORE_COLOR)
  screen.blit(t1, (40,20))
  screen.blit(t2, (WIDTH-150,20))

def splash(screen, message):
  overlay = pg.Surface((WIDTH,HEIGHT))
  overlay.set_alpha(200)
  overlay.fill((255,255,255))
  screen.blit(overlay,(0,0))
  text = splash_font.render(message,True,(0,0,0))
  screen.blit(text,(WIDTH//2-text.get_width()//2, HEIGHT//2-text.get_height()//2))
  pg.display.flip()
  pg.time.delay(1500)

def start_menu(screen):
  start = Button("START GAME", WIDTH//2-120, HEIGHT//2, 240,70)
  exit_btn = Button("EXIT", WIDTH//2-120, HEIGHT//2+100, 240,70)

  while True:
    screen.fill((30,30,60))
    title = menu_font.render("AIR HOCKEY", True, (255,255,255))
    screen.blit(title,(WIDTH//2-title.get_width()//2, HEIGHT//3))
    start.draw(screen)
    exit_btn.draw(screen)
    pg.display.update()

    for event in pg.event.get():
      if event.type == pg.QUIT:   sys.exit()
      if start.clicked(event):    return
      if exit_btn.clicked(event): sys.exit()


def main():
  pg.init()
  screen = pg.display.set_mode(SIZE)
  pg.display.set_caption("Air Hockey")
  clock = pg.time.Clock()

  while True:
    start_menu(screen)
    p1 = Paddle(100, HEIGHT/2, {"up":pg.K_w,"down":pg.K_s,"left":pg.K_a,"right":pg.K_d}, "left")
    p2 = Paddle(RINK_WIDTH-100, HEIGHT/2, {"up":pg.K_UP,"down":pg.K_DOWN,"left":pg.K_LEFT,"right":pg.K_RIGHT}, "right")
    puck = Puck()
    all_sprites = pg.sprite.Group(p1, p2, puck)

    score1, score2 = 0, 0
    game_over = False

    while not game_over:
      for event in pg.event.get():
        if event.type == pg.QUIT: sys.exit()

      pressed = pg.key.get_pressed()
      puck.update(p1, p2)
      p1.update(pressed)
      p2.update(pressed)

      p1.rect.clamp_ip(left_half)
      p2.rect.clamp_ip(right_half)

      goal = puck.goal_status()

      if goal == "RIGHT":
        score1 += 1
        splash(screen, "PLAYER 1 SCORED!")
        puck.reset(1)
      if goal == "LEFT":
        score2 += 1
        splash(screen, "PLAYER 2 SCORED!")
        puck.reset(-1)
      if score1 == WIN_SCORE:
        splash(screen, "PLAYER 1 WINS!")
        game_over = True
      if score2 == WIN_SCORE:
        splash(screen, "PLAYER 2 WINS!")
        game_over = True

      draw_rink(screen)
      all_sprites.draw(screen)
      draw_score(screen, score1, score2)
      pg.display.flip()
      clock.tick(60)

if __name__ == "__main__":
    main()
