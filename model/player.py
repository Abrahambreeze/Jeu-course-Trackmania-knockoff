"""Un joueur de la course."""

from model.car import Car
from model.tile import Tile


class Player:
    """Un joueur : sa voiture, ses tours et ses points de passage.

    respawn : endroit (x, y, angle) où la voiture revient après une chute.
    current_tile : la case de la frame d'avant, pour ne lancer un bloc
    qu'une seule fois quand on arrive dessus.
    """

    def __init__(self, number: int, start_tile: Tile, start_angle: float):
        """Place le joueur sur sa case de départ."""
        x, y = start_tile.center()
        self.number = number
        self.car = Car(x, y, start_angle)
        self.laps = 0
        self.checkpoints_passed: set[int] = set()
        self.respawn = (x, y, start_angle)
        self.current_tile: Tile | None = start_tile
        self.finish_time: float | None = None

    def set_respawn(self, tile: Tile) -> None:
        """Enregistre cette case comme point de retour."""
        x, y = tile.center()
        self.respawn = (x, y, self.car.angle)

    def fall_into_void(self) -> None:
        """Renvoie la voiture au dernier point de passage, à l'arrêt."""
        x, y, angle = self.respawn
        self.car.reset(x, y, angle)
        self.current_tile = None
