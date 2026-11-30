"""La vue : dessine le jeu avec pygame."""

import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_CARS, COLOR_WINDSHIELD, CAR_LENGTH, CAR_WIDTH,
    GameState
)
from model.game_model import GameModel
from model.car import Car
from model.circuit import Circuit
from model.player import Player
from model.race import Race
from model.tile import Tile
from model.block import StartBlock, Checkpoint, FinishLine, Boost

# Couleur de chaque terrain.
TERRAIN_COLORS = {
    "route": (78, 80, 92),
    "herbe": (56, 150, 64),
    "terre": (139, 92, 52),
    "glace": (175, 222, 240),
    "vide": COLOR_BG,
}


def _shade(color: tuple[int, int, int], delta: int) -> tuple[int, int, int]:
    """Rend une couleur plus claire (delta > 0) ou plus foncée (delta < 0)."""
    return tuple(max(0, min(255, c + delta)) for c in color)


class GameView:
    """Dessine le jeu à l'écran. Elle lit le modèle mais ne le modifie jamais."""

    def __init__(self, screen: pygame.Surface):
        """Prépare les polices et les images des voitures."""
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 96, bold=True)
        self.car_sprites = {number: self._build_car_sprite(color)
                            for number, color in COLOR_CARS.items()}
        self._circuit_surface: pygame.Surface | None = None
        self._cached_circuit: Circuit | None = None

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran qui correspond à l'état du jeu."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu()
        elif model.state == GameState.CIRCUIT_SELECT:
            self._draw_circuit_select(model)
        elif model.state == GameState.RACING:
            self._draw_race(model.race)
        elif model.state == GameState.RESULTS:
            self._draw_race(model.race)
            self._draw_results(model.race)
        pygame.display.flip()

    # --- Menus ---
    def _draw_title(self, text: str) -> None:
        """Affiche un titre en haut."""
        title_surf = self.font.render(text, True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(
            center=(WINDOW_WIDTH // 2, 160)))

    def _draw_button(self, label: str, y: int, highlighted: bool) -> None:
        """Dessine un bouton à la hauteur y."""
        cx = WINDOW_WIDTH // 2
        rect = pygame.Rect(cx - 140, y - 25, 280, 50)
        border = COLOR_ACCENT if highlighted else COLOR_PANEL_BORDER
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=8)
        text_surf = self.font.render(
            label, True, COLOR_ACCENT if highlighted else COLOR_TEXT)
        self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_hint(self, text: str) -> None:
        """Affiche une aide en bas."""
        hint = self.font.render(text, True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=(WINDOW_WIDTH // 2, 700)))

    def _draw_menu(self) -> None:
        """Écran du menu."""
        self._draw_title("Jeu de course 2D")
        self._draw_button("JOUER (Entrée)", 320, highlighted=True)
        self._draw_button("QUITTER (Échap)", 400, highlighted=False)
        self._draw_hint("Joueur 1 : Z Q S D        Joueur 2 : flèches")

    def _draw_circuit_select(self, model: GameModel) -> None:
        """Écran de choix du circuit."""
        self._draw_title("Choisissez un circuit")
        for i, name in enumerate(model.circuit_names):
            self._draw_button(name, 280 + i * 80,
                              highlighted=(i == model.selected_index))
        self._draw_hint("Haut/Bas : choisir   Entrée : lancer   Échap : retour")

    # --- Course ---
    def _draw_race(self, race: Race) -> None:
        """Dessine le circuit, les voitures et les panneaux."""
        self.screen.blit(self._get_circuit_surface(race.circuit), (0, 0))
        for player in race.players:
            self._draw_car(player.car, player.number)
        for player in race.players:
            self._draw_player_hud(player, race)
        self._draw_timer(race)
        if not race.is_started():
            self._draw_countdown(race)

    def _get_circuit_surface(self, circuit: Circuit) -> pygame.Surface:
        """Renvoie l'image du circuit (dessinée une seule fois, puis gardée)."""
        if circuit is not self._cached_circuit:
            surface = pygame.Surface((circuit.pixel_width(), circuit.pixel_height()))
            surface.fill(COLOR_BG)
            for tile in circuit.all_tiles():
                self._draw_tile(surface, tile)
            self._circuit_surface = surface
            self._cached_circuit = circuit
        return self._circuit_surface

    def _draw_tile(self, surface: pygame.Surface, tile: Tile) -> None:
        """Dessine une case : son terrain, puis son bloc."""
        rect = pygame.Rect(tile.col * TILE_SIZE, tile.row * TILE_SIZE,
                           TILE_SIZE, TILE_SIZE)
        name = tile.terrain.name
        if name == "vide":
            return
        color = TERRAIN_COLORS[name]
        pygame.draw.rect(surface, color, rect)

        # Un petit motif pour reconnaître chaque terrain.
        if name == "herbe":
            for i in range(0, TILE_SIZE, 16):
                pygame.draw.line(surface, _shade(color, 12),
                                 (rect.x, rect.y + i), (rect.right, rect.y + i), 6)
        elif name == "terre":
            for dx, dy in ((12, 14), (40, 22), (24, 46), (52, 52), (6, 38)):
                pygame.draw.circle(surface, _shade(color, -22),
                                   (rect.x + dx, rect.y + dy), 3)
        elif name == "glace":
            pygame.draw.line(surface, (240, 250, 255),
                             (rect.x + 10, rect.bottom - 14), (rect.x + 30, rect.y + 14), 3)
            pygame.draw.line(surface, (240, 250, 255),
                             (rect.x + 34, rect.bottom - 10), (rect.x + 50, rect.y + 24), 2)
        pygame.draw.rect(surface, _shade(color, -10), rect, 1)

        block = tile.block
        if isinstance(block, FinishLine):
            self._draw_checkerboard(surface, rect)
        elif isinstance(block, Checkpoint):
            overlay = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            overlay.fill((255, 210, 0, 90))
            surface.blit(overlay, rect)
            label = self.small_font.render(f"C{block.index + 1}", True, (255, 240, 150))
            surface.blit(label, label.get_rect(center=rect.center))
        elif isinstance(block, Boost):
            self._draw_boost(surface, rect)
        elif isinstance(block, StartBlock):
            pygame.draw.rect(surface, (230, 230, 230), rect.inflate(-8, -8), 2)
            label = self.small_font.render(str(block.player_number), True,
                                           COLOR_CARS[block.player_number])
            surface.blit(label, label.get_rect(center=rect.center))

    @staticmethod
    def _draw_checkerboard(surface: pygame.Surface, rect: pygame.Rect) -> None:
        """Dessine le damier de la ligne d'arrivée."""
        size = TILE_SIZE // 4
        for i in range(4):
            for j in range(4):
                color = (245, 245, 245) if (i + j) % 2 == 0 else (20, 20, 20)
                pygame.draw.rect(surface, color,
                                 (rect.x + i * size, rect.y + j * size, size, size))

    @staticmethod
    def _draw_boost(surface: pygame.Surface, rect: pygame.Rect) -> None:
        """Dessine une case de boost."""
        pygame.draw.rect(surface, (255, 140, 0), rect.inflate(-6, -6), border_radius=6)
        cx, cy = rect.center
        for offset in (-10, 6):
            points = [(cx + offset - 8, cy - 14), (cx + offset + 6, cy),
                      (cx + offset - 8, cy + 14)]
            pygame.draw.lines(surface, (255, 240, 120), False, points, 5)

    def _build_car_sprite(self, color: tuple[int, int, int]) -> pygame.Surface:
        """Crée l'image d'une voiture (le pare-brise montre l'avant)."""
        surf = pygame.Surface((CAR_LENGTH, CAR_WIDTH), pygame.SRCALPHA)
        pygame.draw.rect(surf, color, surf.get_rect(), border_radius=6)
        windshield = pygame.Rect(CAR_LENGTH - 20, 4, 8, CAR_WIDTH - 8)
        pygame.draw.rect(surf, COLOR_WINDSHIELD, windshield, border_radius=2)
        return surf

    def _draw_car(self, car: Car, number: int) -> None:
        """Dessine une voiture tournée selon son angle."""
        if car.boost_time > 0:
            pygame.draw.circle(self.screen, (255, 170, 0),
                               (round(car.x), round(car.y)), 30, 3)
        rotated = pygame.transform.rotate(self.car_sprites[number], car.angle)
        rect = rotated.get_rect(center=(round(car.x), round(car.y)))
        self.screen.blit(rotated, rect)

    def _draw_player_hud(self, player: Player, race: Race) -> None:
        """Affiche le panneau d'un joueur : tour, points de passage, vitesse."""
        width, height = 250, 50
        x = 6 if player.number == 1 else WINDOW_WIDTH - width - 6
        panel = pygame.Surface((width, height), pygame.SRCALPHA)
        panel.fill((10, 10, 20, 200))
        self.screen.blit(panel, (x, 6))
        pygame.draw.rect(self.screen, COLOR_CARS[player.number],
                         (x, 6, width, height), 2, border_radius=4)

        lap = min(player.laps + 1, race.circuit.laps)
        line1 = (f"J{player.number}  Tour {lap}/{race.circuit.laps}   "
                 f"CP {len(player.checkpoints_passed)}/{race.circuit.checkpoint_count}")
        line2 = f"{abs(player.car.speed()):3.0f} px/s"
        self.screen.blit(self.small_font.render(line1, True, COLOR_TEXT), (x + 8, 9))
        self.screen.blit(self.small_font.render(line2, True, COLOR_TEXT), (x + 8, 31))

        effects = []
        if player.car.boost_time > 0:
            effects.append("BOOST")
        if player.car.is_drifting:
            effects.append("DÉRAPAGE")
        if effects:
            surf = self.small_font.render(" ".join(effects), True, COLOR_ACCENT)
            self.screen.blit(surf, (x + width - surf.get_width() - 8, 31))

    def _draw_timer(self, race: Race) -> None:
        """Affiche le chronomètre."""
        surf = self.font.render(f"{race.elapsed:6.1f} s", True, COLOR_TEXT)
        rect = surf.get_rect(center=(WINDOW_WIDTH // 2, 24))
        pygame.draw.rect(self.screen, (10, 10, 20), rect.inflate(20, 8), border_radius=6)
        self.screen.blit(surf, rect)

    def _draw_countdown(self, race: Race) -> None:
        """Affiche le compte à rebours."""
        value = int(race.countdown) + 1
        surf = self.big_font.render(str(value), True, COLOR_ACCENT)
        self.screen.blit(surf, surf.get_rect(center=(WINDOW_WIDTH // 2,
                                                     WINDOW_HEIGHT // 2)))

    def _draw_results(self, race: Race) -> None:
        """Affiche le vainqueur et son temps."""
        overlay = pygame.Surface((WINDOW_WIDTH, 200), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, WINDOW_HEIGHT // 2 - 100))
        winner = race.winner
        title = self.big_font.render(f"Joueur {winner.number} gagne !", True,
                                     COLOR_CARS[winner.number])
        self.screen.blit(title, title.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 20)))
        info = self.font.render(
            f"Temps : {winner.finish_time:.1f} s      Entrée : menu", True, COLOR_TEXT)
        self.screen.blit(info, info.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60)))
