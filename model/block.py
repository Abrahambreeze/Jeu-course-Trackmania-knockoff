"""Les blocs posés sur les cases (départ, point de passage, arrivée, boost)."""

from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # seulement pour les annotations de type
    from model.player import Player
    from model.race import Race


class Block:
    """Classe parente des blocs. Chaque bloc redéfinit on_enter()."""

    def on_enter(self, player: Player, race: Race) -> None:
        """Effet du bloc quand une voiture arrive sur la case (rien par défaut)."""


class StartBlock(Block):
    """Case de départ d'un joueur."""

    def __init__(self, player_number: int):
        """player_number : 1 ou 2."""
        self.player_number = player_number


class Checkpoint(Block):
    """Point de passage. Les cases avec le même index forment un seul point."""

    def __init__(self, index: int):
        """index : numéro du point de passage (0, 1, 2...)."""
        self.index = index

    def on_enter(self, player: Player, race: Race) -> None:
        """Prévient la course que le joueur est passé ici."""
        race.on_checkpoint(player, self)


class FinishLine(Block):
    """Ligne d'arrivée."""

    def on_enter(self, player: Player, race: Race) -> None:
        """Prévient la course que le joueur a passé la ligne."""
        race.on_finish_line(player)


class Boost(Block):
    """Bloc de boost : la voiture accélère pendant un court moment."""

    def __init__(self, duration: float = 0.6):
        """duration : durée du boost en secondes."""
        self.duration = duration

    def on_enter(self, player: Player, race: Race) -> None:
        """Lance le boost de la voiture."""
        player.car.start_boost(self.duration)
