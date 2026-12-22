import random
import pygame
from contrat import NIVEAUX  # Importer les niveaux du contrat

# BONUS
BONUS = {
    "coeur": "Cœur : +1 vie",
    "bouclier": "Bouclier : annule le prochain contact"
}


# 1. CHOISIR DES POSITIONS
def choisir(zone, interdits, n):
    positions = [p for p in zone if p not in interdits]
    random.shuffle(positions)
    return positions[:n]


# 2. PLACER LES PIECES
def placer_objets(zone, interdits, n):
    return set(choisir(zone, interdits, n))


# 3. PLACER LES BONUS
def placer_bonus(zone, interdits, n):
    return {
        p: random.choice(list(BONUS))
        for p in choisir(zone, interdits, n)
    }


# 4. GERER LE RAMASSAGE
def collecter(S):
    position = tuple(S["joueur"])

    if position in S["objets"]:
        S["objets"].remove(position)
        S["score"] += 10

    if position in S["bonus"]:
        bonus = S["bonus"].pop(position)

        if bonus == "coeur":
            S["vies"] = min(5, S["vies"] + 1)

        elif bonus == "bouclier":
            S["bouclier"] = True


# 5. VERIFIER LA SORTIE
def sortie_ouverte(S):
    return len(S["objets"]) == 0


# 6. CALCULER LE SCORE FINAL
def score_final(S):
    score = S["total"] * 10 + max(0, 120 - S["temps"]) + S["vies"] * 20
    return round(score * NIVEAUX[S["niveau"]]["mult"])


# 7. DESSINER LES ELEMENTS
def dessiner_collecte(ecran, S, taille_case=30):

    def centre(position):
        x, y = position
        return (x * taille_case + taille_case // 2,
                y * taille_case + taille_case // 2)

    # Sortie
    if sortie_ouverte(S):
        x, y = S["sortie"]
        pygame.draw.rect(ecran, (31, 157, 85),
                         (x * taille_case + 2, y * taille_case + 2,
                          taille_case - 4, taille_case - 4), 3)

    # Pièces
    for p in S["objets"]:
        pygame.draw.circle(ecran, (224, 161, 0),
                           centre(p), taille_case // 5)

    # Bonus
    for p, bonus in S["bonus"].items():
        cx, cy = centre(p)

        if bonus == "coeur":
            couleur = (224, 69, 123)
            pygame.draw.circle(ecran, couleur, (cx - 4, cy - 3), 5)
            pygame.draw.circle(ecran, couleur, (cx + 4, cy - 3), 5)
            pygame.draw.polygon(ecran, couleur,
                                [(cx - 8, cy - 1), (cx + 8, cy - 1),
                                 (cx, cy + 10)])

        elif bonus == "bouclier":
            pygame.draw.polygon(ecran, (240, 138, 36),
                                [(cx - 8, cy - 8), (cx + 8, cy - 8),
                                 (cx + 8, cy + 1), (cx, cy + 10),
                                 (cx - 8, cy + 1)])

    # Bouclier du joueur
    if S["bouclier"]:
        pygame.draw.circle(ecran, (240, 138, 36),
                           centre(S["joueur"]), taille_case // 2, 3)