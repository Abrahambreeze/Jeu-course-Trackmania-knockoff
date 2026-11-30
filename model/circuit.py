"""Le circuit : une grille de cases."""

from constants import TILE_SIZE
from model.tile import Tile
from model.terrain import Terrain, Road, Grass, Dirt, Ice, Void
from model.block import Block, StartBlock, Checkpoint, FinishLine, Boost


# Un seul objet par terrain, partagé par toutes les cases.
TERRAINS: dict[str, Terrain] = {
    "R": Road(),
    "G": Grass(),
    "D": Dirt(),
    "I": Ice(),
    ".": Void(),
}

VOID = TERRAINS["."]


class Circuit:
    """Un circuit : sa grille de cases (grid[row][col]) et ses règles."""

    def __init__(self, name: str, grid: list[list[Tile]], laps: int,
                 start_angle: float):
        """Crée le circuit et trouve les départs et les points de passage."""
        self.name = name
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0
        self.laps = laps
        self.start_angle = start_angle

        self.start_tiles: dict[int, Tile] = {}
        checkpoint_indexes = set()
        for tile in self.all_tiles():
            if isinstance(tile.block, StartBlock):
                self.start_tiles[tile.block.player_number] = tile
            elif isinstance(tile.block, Checkpoint):
                checkpoint_indexes.add(tile.block.index)
        self.checkpoint_count = len(checkpoint_indexes)

    @classmethod
    def from_description(cls, name: str, description: dict) -> "Circuit":
        """Crée un circuit à partir de son texte (voir circuit_library.py)."""
        grid: list[list[Tile]] = []
        for row_idx, line in enumerate(description["layout"]):
            row = [cls._parse_char(char, col_idx, row_idx)
                   for col_idx, char in enumerate(line)]
            grid.append(row)
        return cls(name, grid, description["laps"], description["start_angle"])

    @staticmethod
    def _parse_char(char: str, col: int, row: int) -> Tile:
        """Transforme un caractère en case."""
        if char in TERRAINS:
            return Tile(col, row, TERRAINS[char])

        block: Block
        if char in "12":
            block = StartBlock(int(char))
        elif char == "F":
            block = FinishLine()
        elif char == "B":
            block = Boost()
        elif char.islower():
            block = Checkpoint(ord(char) - ord("a"))  # 'a' -> 0, 'b' -> 1…
        else:
            raise ValueError(f"Caractère inconnu '{char}' en ({col}, {row})")
        return Tile(col, row, TERRAINS["R"], block)

    def all_tiles(self):
        """Donne toutes les cases, une par une."""
        for row in self.grid:
            yield from row

    def get_tile(self, col: int, row: int) -> Tile | None:
        """Renvoie la case (col, row), ou None si on est hors de la grille."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        """Renvoie la case sous le point (px, py)."""
        return self.get_tile(int(px // TILE_SIZE), int(py // TILE_SIZE))

    def get_terrain_at_pixel(self, px: float, py: float) -> Terrain:
        """Renvoie le terrain sous le point (px, py). Hors de la carte : vide."""
        tile = self.get_tile_at_pixel(px, py)
        return tile.terrain if tile is not None else VOID

    def pixel_width(self) -> int:
        """Largeur en pixels."""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Hauteur en pixels."""
        return self.rows * TILE_SIZE
