import pygame, random

# Initialize Pygame
pygame.init()

# Constants
CELL_SIZE = 30
COLS, ROWS = 10, 20
WIDTH, HEIGHT = COLS*CELL_SIZE, ROWS*CELL_SIZE
FPS = 60

# Colors
BLACK = (0,0,0)
GRAY = (128,128,128)
COLORS = [
    (0,255,255),    # I
    (0,0,255),      # J
    (255,165,0),    # L
    (255,255,0),    # O
    (0,255,0),      # S
    (128,0,128),    # T
    (255,0,0),      # Z
]

# Tetromino shapes
SHAPES = {
    'I': [[1,1,1,1]],
    'J': [[2,0,0],[2,2,2]],
    'L': [[0,0,3],[3,3,3]],
    'O': [[4,4],[4,4]],
    'S': [[0,5,5],[5,5,0]],
    'T': [[0,6,0],[6,6,6]],
    'Z': [[7,7,0],[0,7,7]]
}

# Rotation function (clockwise)
def rotate(shape):
    return [list(row)[::-1] for row in zip(*shape)]

# Piece class
class Piece:
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = COLORS[list(SHAPES.values()).index(shape)]
        self.rotation = 0

    def image(self):
        return self.shape

# Create empty grid
def create_grid(locked={}):
    grid = [[BLACK for _ in range(COLS)] for _ in range(ROWS)]
    for y in range(ROWS):
        for x in range(COLS):
            if (x,y) in locked:
                grid[y][x] = locked[(x,y)]
    return grid

# Convert piece to grid positions
def convert_shape_format(piece):
    positions = []
    shape = piece.shape
    for i,row in enumerate(shape):
        for j,val in enumerate(row):
            if val != 0:
                positions.append((piece.x + j, piece.y + i))
    return positions

# Check if position is valid
def valid_space(piece, grid):
    accepted = [[(x,y) for x in range(COLS) if grid[y][x] == BLACK] for y in range(ROWS)]
    accepted = [x for row in accepted for x in row]
    formatted = convert_shape_format(piece)
    for pos in formatted:
        if pos not in accepted:
            if pos[1] >=0:
                return False
    return True

# Check if player lost
def check_lost(locked):
    for x,y in locked:
        if y < 1:
            return True
    return False

# Get random piece
def get_shape():
    shape = random.choice(list(SHAPES.values()))
    return Piece(COLS//2 - len(shape[0])//2,0,shape)

# Clear full rows
def clear_rows(grid, locked):
    cleared = 0
    for i in range(ROWS-1,-1,-1):
        if BLACK not in grid[i]:
            cleared += 1
            ind = i
            for j in range(COLS):
                try:
                    del locked[(j,i)]
                except:
                    continue
    if cleared > 0:
        for key in sorted(list(locked), key=lambda k:k[1])[::-1]:
            x,y = key
            if y < ind:
                newKey = (x,y+cleared)
                locked[newKey] = locked.pop(key)
    return cleared

# Draw grid
def draw_grid(surface, grid):
    for y in range(ROWS):
        for x in range(COLS):
            pygame.draw.rect(surface, grid[y][x], (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE))
            pygame.draw.rect(surface, GRAY, (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

# Draw entire window
def draw_window(surface, grid, next_piece):
    surface.fill(BLACK)
    draw_grid(surface, grid)

    # Next piece preview
    font = pygame.font.SysFont('comicsans', 20)
    label = font.render("Next:",1,(255,255,255))
    surface.blit(label,(WIDTH+20,50))
    for i,row in enumerate(next_piece.shape):
        for j,val in enumerate(row):
            if val !=0:
                pygame.draw.rect(surface,COLORS[list(SHAPES.values()).index(next_piece.shape)],
                                 (WIDTH + 20 + j*CELL_SIZE, 80 + i*CELL_SIZE, CELL_SIZE, CELL_SIZE))

    pygame.display.update()

# Main game function
def main():
    locked_positions = {}
    grid = create_grid(locked_positions)
    change_piece = False
    run = True
    current_piece = get_shape()
    next_piece = get_shape()
    clock = pygame.time.Clock()
    fall_time = 0
    fall_speed = 0.5

    screen = pygame.display.set_mode((WIDTH+150, HEIGHT))
    pygame.display.set_caption("NES Tetris Clone")

    while run:
        grid = create_grid(locked_positions)
        fall_time += clock.get_rawtime()
        clock.tick(FPS)

        if fall_time/1000 >= fall_speed:
            fall_time = 0
            current_piece.y +=1
            if not valid_space(current_piece, grid):
                current_piece.y -=1
                change_piece = True

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run=False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    current_piece.x -=1
                    if not valid_space(current_piece, grid):
                        current_piece.x +=1
                if event.key == pygame.K_RIGHT:
                    current_piece.x +=1
                    if not valid_space(current_piece, grid):
                        current_piece.x -=1
                if event.key == pygame.K_DOWN:
                    current_piece.y +=1
                    if not valid_space(current_piece, grid):
                        current_piece.y -=1
                if event.key == pygame.K_UP:
                    current_piece.shape = rotate(current_piece.shape)
                    if not valid_space(current_piece, grid):
                        current_piece.shape = rotate(rotate(rotate(current_piece.shape)))  # rotate back
                if event.key == pygame.K_SPACE:
                    while valid_space(current_piece, grid):
                        current_piece.y +=1
                    current_piece.y -=1
                    change_piece = True

        shape_pos = convert_shape_format(current_piece)
        for x,y in shape_pos:
            if y>=0:
                grid[y][x] = current_piece.color

        if change_piece:
            for pos in shape_pos:
                locked_positions[pos] = current_piece.color
            current_piece = next_piece
            next_piece = get_shape()
            change_piece=False
            clear_rows(grid, locked_positions)

        draw_window(screen, grid, next_piece)

        if check_lost(locked_positions):
            run=False

    pygame.quit()

if __name__=="__main__":
    main()
