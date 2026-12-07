import pygame

pygame.font.init()

white = (255, 255, 255)
grey = (60, 60, 60) 
light_grey = (110, 110, 110) 
green = (38, 255, 0)
red = (255, 0, 0)

title_font = pygame.font.SysFont('Impact', 64) 
button_font = pygame.font.SysFont('Impact', 32) 
small_font = pygame.font.SysFont('Impact', 20) 

class Button:

    def __init__(self, text, centre_x, centre_y, width=260, height=60):
        self.text = text
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = (centre_x, centre_y)

    def draw(self, screen):
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        colour = light_grey if hovered else grey
        pygame.draw.rect(screen, colour, self.rect, border_radius=8)
        pygame.draw.rect(screen, white, self.rect, 2, border_radius=8)
        label = button_font.render(self.text, True, white)
        screen.blit(label, label.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)

def draw_centred_text(screen, text, font, colour, y):
    img = font.render(text, True, colour)
    screen.blit(img, img.get_rect(center=(screen.get_width() // 2, y)))

def sound_label(muted):
    return "SOUND: OFF" if muted else "SOUND: ON"

def draw_main_menu(screen, muted, alien_images=()):
    centre_x = screen.get_width() // 2
    draw_centred_text(screen, "SPACE INVADERS", title_font, green, 180)
    draw_centred_text(screen, "By Tyler, Naji and Salman", small_font, white, 225)

    spacing = 80
    start_x = centre_x - (len(alien_images) - 1) * spacing // 2
    for i, img in enumerate(alien_images):
        screen.blit(img, img.get_rect(center=(start_x + i * spacing, 280)))

    buttons = {
        "play": Button("PLAY", centre_x, 420),
        "mute": Button(sound_label(muted), centre_x, 500),
        "quit": Button("QUIT", centre_x, 580),
    }
    for button in buttons.values():
        button.draw(screen)

    draw_centred_text(screen, "ENTER to play   |   M to mute", small_font, white, 700)
    return buttons

def draw_end_screen(screen, won, muted):
    centre_x = screen.get_width() // 2
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    if won:
        draw_centred_text(screen, "YOU WIN!", title_font, green, 260)
    else:
        draw_centred_text(screen, "GAME OVER", title_font, red, 260)

    buttons = {
        "restart": Button("RESTART", centre_x, 420),
        "mute": Button(sound_label(muted), centre_x, 500),
        "quit": Button("QUIT", centre_x, 580),
    }
    for button in buttons.values():
        button.draw(screen)

    draw_centred_text(screen, "ENTER to restart   |   M to mute", small_font, white, 700)
    return buttons