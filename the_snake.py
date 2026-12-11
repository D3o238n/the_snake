"""Classic Snake game implemented with pygame and object-oriented design."""

from random import choice, randrange

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Base object with a position and a body colour."""

    def __init__(self):
        """Place the object at the centre of the board."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = None

    def draw(self):
        """Define the drawing interface for concrete game objects."""
        pass


class Apple(GameObject):
    """Food occupying one randomly chosen board cell."""

    def __init__(self):
        """Set the apple colour and initial position."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position()

    def randomize_position(self):
        """Choose a cell within the board boundaries."""
        self.position = (randrange(GRID_WIDTH) * GRID_SIZE,
                         randrange(GRID_HEIGHT) * GRID_SIZE)

    def draw(self):
        """Draw the apple and its border."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Moving snake represented by a list of grid positions."""

    def __init__(self):
        """Create a one-cell snake facing right."""
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset()

    def get_head_position(self):
        """Return the coordinates of the first segment."""
        return self.positions[0]

    def update_direction(self):
        """Apply the pending direction and clear it."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Advance one cell, wrapping at edges and removing the tail."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        head = ((x + dx * GRID_SIZE) % SCREEN_WIDTH,
                (y + dy * GRID_SIZE) % SCREEN_HEIGHT)
        self.positions.insert(0, head)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Erase the old tail and draw the current body."""
        if self.last and self.last not in self.positions:
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR,
                             pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE)))
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def reset(self):
        """Restore the initial position, length and movement direction."""
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Handle quitting and queue turns without allowing a reversal."""
    directions = {pygame.K_UP: UP, pygame.K_DOWN: DOWN,
                  pygame.K_LEFT: LEFT, pygame.K_RIGHT: RIGHT}
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN and event.key in directions:
            direction = directions[event.key]
            opposite = tuple(-value for value in game_object.direction)
            if direction != opposite:
                game_object.next_direction = direction


def main():
    """Run the game until the player closes the window."""
    pygame.init()
    snake, apple = Snake(), Apple()
    screen.fill(BOARD_BACKGROUND_COLOR)
    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
        if snake.get_head_position() == apple.position:
            snake.length += 1
            if snake.last is not None:
                snake.positions.append(snake.last)
                snake.last = None
            free_cells = [(x * GRID_SIZE, y * GRID_SIZE)
                          for x in range(GRID_WIDTH)
                          for y in range(GRID_HEIGHT)
                          if (x * GRID_SIZE, y * GRID_SIZE)
                          not in snake.positions]
            if free_cells:
                apple.position = choice(free_cells)
            else:
                snake.reset()
                apple.randomize_position()
                screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
