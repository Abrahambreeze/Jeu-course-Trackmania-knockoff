"""Une case du circuit."""

from constants import TILE_SIZE
from model.terrain import Terrain
from model.block import Block


class Tile:
    """Une case : un terrain et, parfois, un bloc."""

    def __init__(self, col: int, row: int, terrain: Terrain,
                 block: Block | None = None):
        """Crée la case (col, row)."""
        self.col = col
        self.row = row
        self.terrain = terrain
        self.block = block

    def center(self) -> tuple[float, float]:
        """Centre de la case, en pixels."""
        return ((self.col + 0.5) * TILE_SIZE, (self.row + 0.5) * TILE_SIZE)
