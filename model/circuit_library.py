"""Les circuits du jeu, écrits en texte (un caractère par case).

Terrains : R route, G herbe, D terre, I glace, . vide
Blocs : 1 et 2 départs, a b c points de passage, F arrivée, B boost
"""

CIRCUITS: dict[str, dict] = {
    "Anneau": {
        "laps": 3,
        "start_angle": 90.0,
        "layout": [
            "GGGGGGGGGGGGGGGG",
            "GRRRBRRaRRRRRRRG",
            "GRRRBRRaRRRRRRRG",
            "GRRGGGGGGGGGGRRG",
            "GRRGGGG..GGGGIIG",
            "GRRGGG....GGGIIG",
            "GFFGGG....GGGbbG",
            "G12GGGG..GGGGIIG",
            "GRRGGGGGGGGGGRRG",
            "GRRDDDDcDDDDDRRG",
            "GRRDDDDcDDDDDRRG",
            "GGGGGGGGGGGGGGGG",
        ],
    },
    "Encoche": {
        "laps": 2,
        "start_angle": 0.0,
        "layout": [
            "................",
            "GR1FRIIIIIRRRRRG",
            "GR2FRIIIIIRRRRRG",
            "GRRGGGGGGG..GRRG",
            "GRRGGGGGGGGGGBBG",
            "GccGGDDDbDDGGRRG",
            "GRRGGDDDbDDGGaaG",
            "GRRGGRR..RRGGRRG",
            "GRRGGRR..RRGGRRG",
            "GRRRRRR..RRRRRRG",
            "GRRRRRR..RRRRRRG",
            "GGGGGGG..GGGGGGG",
        ],
    },
}
