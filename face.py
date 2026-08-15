import pygame
import math
import os

# --- CONFIG ---
WIDTH, HEIGHT = 400, 400
BLUE = (0, 191, 255)
DARK_BLUE = (0, 50, 100)
BLACK = (10, 10, 10)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME) # No window border
pygame.display.set_caption("JARVIS HUD")
clock = pygame.time.Clock()

def draw_glowing_ring(surface, color, center, radius, width, alpha):
    target_rect = pygame.Rect(center[0]-radius, center[1]-radius, radius*2, radius*2)
    shape_surf = pygame.Surface(target_rect.size, pygame.SRCALPHA)
    pygame.draw.circle(shape_surf, (*color, alpha), (radius, radius), radius, width)
    surface.blit(shape_surf, target_rect)

angle = 0
pulse = 0
growing = True

running = True
while running:
    screen.fill(BLACK)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False

    # 1. Check if Jarvis is talking
    is_talking = os.path.exists("jarvis_is_talking.lock")

    # 2. Update Animation Logic
    angle += 2
    if is_talking:
        # Rapid pulse when talking
        if growing: pulse += 5
        else: pulse -= 5
        if pulse > 50: growing = False
        if pulse < 10: growing = True
    else:
        # Slow breath pulse when standby
        pulse = 10 + 5 * math.sin(pygame.time.get_ticks() * 0.002)

    center = (WIDTH // 2, HEIGHT // 2)

    # 3. Draw 3D-style Concentric Rings
    # Outer spinning ring
    for i in range(4):
        start_angle = math.radians(angle + (i * 90))
        end_angle = math.radians(angle + 60 + (i * 90))
        pygame.draw.arc(screen, BLUE, (50-pulse//4, 50-pulse//4, 300+pulse//2, 300+pulse//2), start_angle, end_angle, 3)

    # Inner glowing core
    draw_glowing_ring(screen, BLUE, center, int(60 + pulse), 0, 50) # Outer glow
    draw_glowing_ring(screen, BLUE, center, int(40 + pulse//2), 0, 150) # Inner core
    
    # Static Hexagon details
    for i in range(6):
        rad = math.radians(i * 60)
        x = center[0] + 120 * math.cos(rad)
        y = center[1] + 120 * math.sin(rad)
        pygame.draw.circle(screen, DARK_BLUE, (int(x), int(y)), 5)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()