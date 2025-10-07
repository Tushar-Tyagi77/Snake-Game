import pygame
from pygame.locals import *
import time
import random

size = 40
screen_width = 1000
screen_height = 800

class Apple:
    def __init__(self, parent_screen):
        self.parent_screen = parent_screen
        self.image = pygame.image.load("apple.jpg").convert_alpha()
        self.image = pygame.transform.scale(self.image, (size, size))
        self.move()  # place apple randomly initially

    def draw(self):
        self.parent_screen.blit(self.image, (self.x, self.y))

    def move(self):
        # Random position, aligned with grid
        self.x = random.randint(0, (screen_width - size) // size) * size
        self.y = random.randint(0, (screen_height - size) // size) * size


class Snake:
    def __init__(self, surface, length):
        self.parent_screen = surface
        self.block_size = size
        self.block = pygame.image.load("block.jpg").convert_alpha()
        self.block = pygame.transform.scale(self.block, (self.block_size, self.block_size))

        self.length = length
        # Start from middle of screen
        start_x = (screen_width // 2) // size * size
        start_y = (screen_height // 2) // size * size
        self.x = [start_x - i * self.block_size for i in range(length)]
        self.y = [start_y] * length
        self.direction = 'right'

    def draw(self):
        for i in range(self.length):
            self.parent_screen.blit(self.block, (self.x[i], self.y[i]))

    def increase_length(self):
        self.length += 1
        self.x.append(-1)
        self.y.append(-1)

    def move_up(self):
        if self.direction != 'down':
            self.direction = 'up'

    def move_down(self):
        if self.direction != 'up':
            self.direction = 'down'

    def move_left(self):
        if self.direction != 'right':
            self.direction = 'left'

    def move_right(self):
        if self.direction != 'left':
            self.direction = 'right'

    def walk(self):
        for i in range(self.length - 1, 0, -1):
            self.x[i] = self.x[i - 1]
            self.y[i] = self.y[i - 1]

        if self.direction == 'up':
            self.y[0] -= self.block_size
        elif self.direction == 'down':
            self.y[0] += self.block_size
        elif self.direction == 'left':
            self.x[0] -= self.block_size
        elif self.direction == 'right':
            self.x[0] += self.block_size

        self.draw()


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        self.surface = pygame.display.set_mode((screen_width, screen_height))
        pygame.display.set_caption("Snake Game")

        self.snake = Snake(self.surface, 3)
        self.apple = Apple(self.surface)
        self.font = pygame.font.SysFont('arial', 30)
        self.score = 0

        # Load sounds
        pygame.mixer.music.load("bg_music_1.mp3")
        pygame.mixer.music.play(-1, 0)
        self.crash_sound = pygame.mixer.Sound("crash.mp3")
        self.ding_sound = pygame.mixer.Sound("ding.mp3")

        # Load background image
        self.bg_image = pygame.image.load("background.jpg").convert()
        self.bg_image = pygame.transform.scale(self.bg_image, (screen_width, screen_height))

    def is_collision(self, x1, y1, x2, y2):
        return x1 == x2 and y1 == y2

    def render_score(self):
        score_text = self.font.render(f"Score: {self.score}", True, (255,20,147))
        self.surface.blit(score_text, (10,10))

    def play(self):
        # Draw background
        self.surface.blit(self.bg_image, (0,0))

        self.snake.walk()
        self.apple.draw()
        self.render_score()

        # Check collision with apple
        if self.is_collision(self.snake.x[0], self.snake.y[0], self.apple.x, self.apple.y):
            self.snake.increase_length()
            self.apple.move()
            self.score += 10
            self.ding_sound.play()

        pygame.display.flip()

        # Boundary check
        if self.snake.x[0] < 0 or self.snake.x[0] >= screen_width or self.snake.y[0] < 0 or self.snake.y[0] >= screen_height:
            self.crash_sound.play()
            raise Exception("Hit the boundary")

        # Self collision
        for i in range(1, self.snake.length):
            if self.snake.x[0] == self.snake.x[i] and self.snake.y[0] == self.snake.y[i]:
                self.crash_sound.play()
                raise Exception("Hit itself")

    def show_game_over(self):
        self.surface.fill((255, 255, 255))
        line1 = self.font.render(f"Game Over! Your Score: {self.score}", True, (255,0,0))
        line2 = self.font.render("Press Enter to Play Again or Esc to Exit", True, (0,0,0))
        self.surface.blit(line1, (200, 300))
        self.surface.blit(line2, (200, 350))
        pygame.display.flip()

    def reset(self):
        self.snake = Snake(self.surface, 5)
        self.apple = Apple(self.surface)
        self.score = 0

    def run(self):
        running = True
        pause = False

        while running:
            for event in pygame.event.get():
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        running = False
                    if event.key == K_RETURN and pause:
                        pause = False
                        self.reset()
                    if not pause:
                        if event.key == K_UP:
                            self.snake.move_up()
                        elif event.key == K_DOWN:
                            self.snake.move_down()
                        elif event.key == K_LEFT:
                            self.snake.move_left()
                        elif event.key == K_RIGHT:
                            self.snake.move_right()
                elif event.type == QUIT:
                    running = False

            try:
                if not pause:
                    self.play()
            except Exception:
                self.show_game_over()
                pause = True

            time.sleep(0.2)


if __name__ == "__main__":
    game = Game()
    game.run()
