"""Les terrains et leurs valeurs d'adhérence."""


class Terrain:
    """Classe parente des terrains. Les sous-classes changent seulement les valeurs.

    traction : facilité pour accélérer et freiner (1 = route).
    grip : plus il est petit, plus on dérape facilement.
    drift_friction : freinage sur le côté pendant un dérapage.
    is_void : True si la voiture tombe.
    """

    name = "terrain"
    traction = 1.0
    grip = 1600.0
    drift_friction = 1000.0
    is_void = False


class Road(Terrain):
    """Route : bonne traction, on dérape difficilement."""

    name = "route"
    traction = 1.0
    grip = 1600.0
    drift_friction = 1000.0


class Grass(Terrain):
    """Herbe : traction moyenne, on dérape facilement."""

    name = "herbe"
    traction = 0.6
    grip = 900.0
    drift_friction = 700.0


class Dirt(Terrain):
    """Terre : traction moyenne, on dérape très facilement."""

    name = "terre"
    traction = 0.5
    grip = 600.0
    drift_friction = 400.0


class Ice(Terrain):
    """Glace : faible traction, on dérape presque tout le temps."""

    name = "glace"
    traction = 0.25
    grip = 150.0
    drift_friction = 40.0


class Void(Terrain):
    """Vide : la voiture retourne à son dernier point de passage."""

    name = "vide"
    is_void = True
