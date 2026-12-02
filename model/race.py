"""Les règles de la course."""

from model.circuit import Circuit
from model.player import Player
from model.block import Checkpoint

COUNTDOWN_DURATION = 3.0


class Race:
    """Une course à deux joueurs : compte à rebours, tours et vainqueur."""

    def __init__(self, circuit: Circuit):
        """Crée les deux joueurs et lance le compte à rebours."""
        self.circuit = circuit
        self.players = [Player(number, circuit.start_tiles[number],
                               circuit.start_angle)
                        for number in (1, 2)]
        self.countdown = COUNTDOWN_DURATION
        self.elapsed = 0.0
        self.winner: Player | None = None

    def is_started(self) -> bool:
        """True quand le compte à rebours est fini."""
        return self.countdown <= 0

    def is_finished(self) -> bool:
        """True quand un joueur a gagné."""
        return self.winner is not None

    def update(self, dt: float) -> None:
        """Fait avancer la course de dt secondes."""
        if self.is_finished():
            return

        if not self.is_started():
            self.countdown -= dt
            for player in self.players:
                player.car.clear_inputs()  # personne ne bouge avant le départ
            return

        self.elapsed += dt
        for player in self.players:
            self._update_player(player, dt)

    def _update_player(self, player: Player, dt: float) -> None:
        """Déplace la voiture, puis applique l'effet de la case."""
        car = player.car
        terrain = self.circuit.get_terrain_at_pixel(car.x, car.y)
        car.update(dt, terrain)

        if self.circuit.get_terrain_at_pixel(car.x, car.y).is_void:
            player.fall_into_void()
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)
        if tile is not player.current_tile:
            player.current_tile = tile
            if tile.block is not None:
                tile.block.on_enter(player, self)

    def on_checkpoint(self, player: Player, checkpoint: Checkpoint) -> None:
        """Le joueur passe un point de passage."""
        player.checkpoints_passed.add(checkpoint.index)
        player.set_respawn(player.current_tile)

    def on_finish_line(self, player: Player) -> None:
        """Le joueur passe la ligne : un tour compte s'il a tous les points de passage."""
        if len(player.checkpoints_passed) < self.circuit.checkpoint_count:
            return  # il manque des points de passage

        player.laps += 1
        player.checkpoints_passed.clear()
        player.set_respawn(player.current_tile)
        if player.laps >= self.circuit.laps and self.winner is None:
            player.finish_time = self.elapsed
            self.winner = player
