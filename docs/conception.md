# Conception des classes

## 1. Noms relevés dans le sujet

| Nom | Classe ou attribut ? | Justification |
|---|---|---|
| voiture | **classe** `Car` | position, vitesse, angle + méthodes de conduite |
| circuit | **classe** `Circuit` | grille de cases, recherche de case |
| case | **classe** `Tile` | contient un terrain et éventuellement un bloc |
| terrain (route, herbe, terre, glace, vide) | **classes** `Terrain` + sous-classes | chacun a ses coefficients ; le vide a un comportement spécial |
| bloc (départ, passage, arrivée, boost) | **classes** `Block` + sous-classes | chacun a un effet différent quand on entre sur la case |
| course (tours, points de passage, vainqueur) | **classe** `Race` | règles de la course |
| joueur | **classe** `Player` | voiture + progression dans la course |
| vitesse, angle, nombre de tours, traction… | attributs | ce sont de simples valeurs |
| menu, état du jeu | attribut `state` de `GameModel` | valeur de l'automate |
| écran / affichage | **classe** `GameView` (vue) | |
| clavier / boucle | **classes** `GameController`, `InputHandler` (contrôleur) | |

## 2. Classes, attributs et méthodes (état actuel du code)

**Modèle**
- `GameModel` : `state: str`, `circuit_names: list[str]`, `selected_index: int`, `race: Race | None`
  - `select_next_circuit()`, `select_previous_circuit()`, `start_race()`, `update(dt: float)`
- `Race` : `circuit: Circuit`, `players: list[Player]`, `countdown: float`, `elapsed: float`, `winner: Player | None`
  - `update(dt)`, `is_started() -> bool`, `is_finished() -> bool`, `on_checkpoint(player, checkpoint)`, `on_finish_line(player)`
- `Player` : `number: int`, `car: Car`, `laps: int`, `checkpoints_passed: set[int]`, `respawn: (x, y, angle)`, `current_tile: Tile | None`, `finish_time: float | None`
  - `set_respawn(tile)`, `fall_into_void()`
- `Car` : `x, y, vx, vy, angle, steering_angle: float`, `is_drifting: bool`, `boost_time: float`
  - commandes : `accelerate()`, `brake()`, `steer_left()`, `steer_right()`
  - `update(dt, terrain)`, `reset(x, y, angle)`, `start_boost(duration)`, `speed() -> float`
- `Circuit` : `name`, `grid: list[list[Tile]]`, `laps`, `start_angle`, `start_tiles: dict[int, Tile]`, `checkpoint_count`
  - `from_description(name, description) -> Circuit`, `get_tile_at_pixel(x, y) -> Tile | None`, `get_terrain_at_pixel(x, y) -> Terrain`
- `Tile` : `col, row: int`, `terrain: Terrain`, `block: Block | None` — `center() -> (float, float)`
- `Terrain` : `name`, `traction`, `grip`, `drift_friction`, `is_void` — sous-classes `Road`, `Grass`, `Dirt`, `Ice`, `Void`
- `Block` : `on_enter(player, race)` — sous-classes `StartBlock`, `Checkpoint`, `FinishLine`, `Boost`

**Vue** : `GameView` — `draw(model)` et les méthodes privées de dessin (menu, circuit, voitures, panneaux, résultats)

**Contrôleur** : `GameController` — `run()`, `handle_events()`, `handle_keydown(key)`, `update()`, `apply_input(car, inputs)` ; `InputHandler(mapping)` — `get_inputs() -> dict` (une instance par joueur)

## 3. Relations

- `Circuit` **est composé** de `Tile` ; une `Tile` **référence** un `Terrain` (partagé entre les cases) et **contient** 0 ou 1 `Block`.
- `Race` **contient** un `Circuit` et 2 `Player` ; chaque `Player` **possède** une `Car`.
- `Road`, `Grass`, `Dirt`, `Ice`, `Void` **héritent** de `Terrain` : elles ne changent que les valeurs des coefficients.
- `StartBlock`, `Checkpoint`, `FinishLine`, `Boost` **héritent** de `Block` et **redéfinissent** `on_enter()` (polymorphisme) : `Race` appelle `tile.block.on_enter(...)` sans savoir de quel bloc il s'agit.

## 4. Diagramme de classes

```mermaid
classDiagram
    class GameModel { state; selected_index; start_race(); update(dt) }
    class Race { countdown; elapsed; winner; update(dt); on_checkpoint(); on_finish_line() }
    class Player { number; laps; checkpoints_passed; respawn; fall_into_void() }
    class Car { x; y; vx; vy; angle; is_drifting; boost_time; accelerate(); brake(); steer_left(); steer_right(); update(dt, terrain) }
    class Circuit { name; laps; checkpoint_count; get_tile_at_pixel(); get_terrain_at_pixel() }
    class Tile { col; row; center() }
    class Terrain { name; traction; grip; drift_friction; is_void }
    class Block { on_enter(player, race) }

    GameModel o-- Race
    Race *-- Circuit
    Race *-- "2" Player
    Player *-- Car
    Circuit *-- "*" Tile
    Tile --> Terrain
    Tile *-- "0..1" Block
    Terrain <|-- Road
    Terrain <|-- Grass
    Terrain <|-- Dirt
    Terrain <|-- Ice
    Terrain <|-- Void
    Block <|-- StartBlock
    Block <|-- Checkpoint
    Block <|-- FinishLine
    Block <|-- Boost

    GameController --> GameModel
    GameController --> GameView
    GameController --> "2" InputHandler
    GameView ..> GameModel : lit
```
