"""Le modèle principal du jeu."""

from constants import GameState
from model.circuit import Circuit
from model.circuit_library import CIRCUITS
from model.race import Race


class GameModel:
    """Tout l'état du jeu : écran actuel, circuit choisi et course.

    Le modèle ne connaît ni le clavier ni l'écran.
    """

    def __init__(self):
        """Le jeu commence dans le menu."""
        self.state: str = GameState.MENU
        self.circuit_names: list[str] = list(CIRCUITS.keys())
        self.selected_index: int = 0
        self.race: Race | None = None

    def select_next_circuit(self) -> None:
        """Sélectionne le circuit suivant."""
        self.selected_index = (self.selected_index + 1) % len(self.circuit_names)

    def select_previous_circuit(self) -> None:
        """Sélectionne le circuit précédent."""
        self.selected_index = (self.selected_index - 1) % len(self.circuit_names)

    def start_race(self) -> None:
        """Lance une course sur le circuit sélectionné."""
        name = self.circuit_names[self.selected_index]
        circuit = Circuit.from_description(name, CIRCUITS[name])
        self.race = Race(circuit)
        self.state = GameState.RACING

    def update(self, dt: float) -> None:
        """Fait avancer la course, et affiche les résultats quand elle est finie."""
        if self.state != GameState.RACING or self.race is None:
            return
        self.race.update(dt)
        if self.race.is_finished():
            self.state = GameState.RESULTS
