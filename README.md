# Jeu de course 2D — Projet POO 2026

Jeu de course de voitures en 2D pour deux joueurs, écrit en Python avec pygame,
selon l'architecture Modèle-Vue-Contrôleur.
## Installation

Python 3.10 ou plus récent est nécessaire.

```bash
git clone https://github.com/Abrahambreeze/Jeu-course-Trackmania-knockoff.git
cd Jeu-course-Trackmania-knockoff
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Avec Python 3.14, si l'installation de pygame échoue, installez pygame-ce
(compatible, aucun changement de code nécessaire) : `pip install pygame-ce`

## Lancer le jeu

```bash
python main.py
```

## Commandes

**Menus** : Haut / Bas pour choisir, Entrée pour valider, Échap pour revenir (ou quitter depuis le menu principal).

**Course** :

| Action | Joueur 1 | Joueur 2 |
|---|---|---|
| Accélérer | Z (ou W) | Flèche haut |
| Freiner / reculer | S | Flèche bas |
| Tourner à gauche | Q (ou A) | Flèche gauche |
| Tourner à droite | D | Flèche droite |
| Utiliser un objet (pas encore utilisé) | Espace | Entrée |

Échap pendant la course ramène au menu.

## Règles

- Passer sur **tous les points de passage (checkpoints)** (C1, C2, C3…) puis sur la **ligne d'arrivée** (damier) valide un tour.
- Le premier joueur à finir tous les tours gagne.
- Tomber dans le **vide** (ou sortir de la carte) renvoie la voiture à son dernier point de passage, à l'arrêt.
- Les **boosts** donnent une poussée.
- Terrains : **route** (bonne adhérence), **herbe** et **terre** (on dérape plus facilement, on accélère moins bien), **glace** (on dérape presque toujours).

## Organisation du code

```
main.py                     point d'entrée
constants.py                réglages et états du jeu
model/                      données et règles (aucun affichage)
    game_model.py           GameModel : état de l'automate, course en cours
    race.py                 Race : compte à rebours, tours, vainqueur
    player.py               Player : voiture + progression
    car.py                  Car : physique de la voiture
    circuit.py              Circuit : grille de cases
    circuit_library.py      description textuelle des circuits
    tile.py                 Tile : une case = un terrain + un bloc éventuel
    terrain.py              Terrain et ses sous-classes (Road, Grass, Dirt, Ice, Void)
    block.py                Block et ses sous-classes (StartBlock, Checkpoint, FinishLine, Boost)
view/game_view.py           GameView : dessin pygame
controller/
    game_controller.py      GameController : boucle de jeu, automate des écrans
    input_handler.py        InputHandler : touches de chaque joueur
docs/                       automates et conception des classes
```

## Répartition du travail et planning

### Répartition

| | Membre A (Oussama) — la voiture | Membre B (Mouadh) — la course | Membre C (Moundir) — circuits et affichage |
|---|---|---|---|
| Modèle | `car.py`, `terrain.py` | `race.py`, `player.py`, `block.py`, `tile.py`, `game_model.py` | `circuit.py`, `circuit_library.py` |
| Vue / Contrôleur | `input_handler.py` | `game_controller.py` | `game_view.py` |
| Autres | réglages de `constants.py`, `README.md` | `docs/automates.md` | `docs/conception.md` |

### Améliorations prévues

| Membre A — la voiture | Membre B — la course | Membre C — circuits et affichage |
|---|---|---|
| Ajuster les réglages après les essais | Écran de pause (nouvel état de l'automate) | Troisième circuit |
| Collision entre les deux voitures | Réapparition orientée vers le prochain point de passage | Traces de pneus pendant un dérapage |
| Tests automatiques de `Car` | Tests automatiques de `Race` | Aperçu du circuit dans le menu de sélection |

### Planning

| Période | Objectif |
|---|---|
| 16 au 22 novembre | Dépôt créé, code poussé, chacun a joué et relu sa partie |
| 23 au 29 novembre | Améliorations personnelles, commits réguliers |
| 30 novembre au 3 décembre | Gel du code, README complet |
| 4 décembre | Rendu du projet |

## Déclaration d'utilisation de l'IA

| Usage | Oui / Non | Détails |
|---|---|---|
| Traduire ou expliquer le sujet | Oui | L'IA nous a expliqué l'énoncé du projet et le TP. |
| Aide à la conception | Oui | Choix des classes (Car, Terrain, Block, Tile, Circuit, Player, Race) et organisation en MVC. |
| Écriture de code | Oui | Une grande partie du code a été générée par l'IA, puis relue, testée et intégrée par l'équipe. |
| Débogage | Oui | Aide pour les erreurs git (conflit de fusion, fins de ligne Windows) et l'installation de pygame. |
| Commentaires et docstrings | Oui | Rédigés avec l'IA, puis simplifiés et relus par l'équipe. |
| Diagramme de classes UML | Oui | Le diagramme de `docs/conception.md` et les automates de `docs/automates.md` ont été faits avec l'IA. |

Chaque membre a relu sa partie du code et l'a ajoutée au dépôt avec ses propres commits.
Nous avons travaillé à comprendre l'ensemble du code pour pouvoir l'expliquer à l'oral.
