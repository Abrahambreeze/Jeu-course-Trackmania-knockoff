# Automates du jeu (Exercice 3)

L'état courant est stocké dans l'attribut `GameModel.state`. Les transitions
sont codées dans `GameController.handle_keydown()` et ses sous-méthodes.

## 1. Automate du code de départ

```mermaid
stateDiagram-v2
    [*] --> MENU
    MENU --> RACING : Entrée
    MENU --> [*] : Échap (quitter)
```

L'état RACING n'a aucune sortie : il est impossible de revenir au menu.

## 2. Automate avec sélection du circuit

```mermaid
stateDiagram-v2
    [*] --> MENU
    MENU --> CIRCUIT_SELECT : Entrée
    MENU --> [*] : Échap (quitter)
    CIRCUIT_SELECT --> CIRCUIT_SELECT : Haut / Bas (change le circuit sélectionné)
    CIRCUIT_SELECT --> RACING : Entrée (charge le circuit)
    CIRCUIT_SELECT --> MENU : Échap
    RACING --> MENU : Échap
    RACING --> RESULTS : un joueur a fini tous ses tours
    RESULTS --> MENU : Entrée ou Échap
```

- États ajoutés : `CIRCUIT_SELECT`, puis `RESULTS` (écran du vainqueur).
- La transition RACING -> RESULTS n'est pas déclenchée par une touche mais
  par le modèle (`GameModel.update()` quand `race.is_finished()`).
- Retour au menu principal : touche Échap, depuis la sélection ou depuis la course.
- Les touches non listées ne changent pas l'état.

## 3. (Facultatif) Automate d'une voiture

```mermaid
stateDiagram-v2
    [*] --> ADHERENCE
    ADHERENCE --> DERAPAGE : |vitesse latérale| > grip × dt
    DERAPAGE --> ADHERENCE : |vitesse latérale| <= grip × dt
```

C'est exactement ce que fait `Car._apply_lateral_grip()` : l'état est stocké
dans `Car.is_drifting`. Le seuil `grip` dépend du terrain : très bas sur la
glace (on dérape presque tout le temps), plus haut sur l'herbe, encore plus
haut sur la route.
