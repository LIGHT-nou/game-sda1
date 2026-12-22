"""Contrat commun (figé le jour 1) : constantes partagées par tous les membres."""
MUR = 1
CHEMIN = 0
LARGEUR = 21
HAUTEUR = 21
TAILLE_CASE = 30    # taille d'une case en pixels

# vitesse = millisecondes entre deux pas d'ennemi, rayon = distance de détection en cases,
# mult = multiplicateur du score final
NIVEAUX = {
    "facile":    {"vitesse": 500, "ennemis": 1, "vies": 5, "rayon": 5, "pieces": 5,  "bonus": 4, "mult": 1},
    "normal":    {"vitesse": 350, "ennemis": 2, "vies": 3, "rayon": 6, "pieces": 8,  "bonus": 3, "mult": 1.5},
    "difficile": {"vitesse": 250, "ennemis": 3, "vies": 2, "rayon": 8, "pieces": 10, "bonus": 2, "mult": 2},
}
