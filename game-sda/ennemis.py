"""Maze Runner - M4 : Ennemis et vies (ennemis.py)."""
import random
import pygame
from contrat import NIVEAUX, TAILLE_CASE
from outils import ok, bfs, distances

DIRECTIONS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DUREE_INVINC = 2      # secondes d'invincibilité après un contact
DISTANCE_MIN = 12     # distance minimale au départ pour créer un ennemi


def creer_ennemis(grille, depart, n):
    # Reçoit la grille, le départ et n ; renvoie la liste de n ennemis.
    dist = distances(grille, depart, None)
    loin = [case for case, d in dist.items() if d >= DISTANCE_MIN]
    positions = random.sample(loin, min(n, len(loin)))
    return [{"pos": p, "etat": "patrouille", "dir": (0, 0)} for p in positions]


def patrouiller(grille, e):
    # Reçoit la grille et un ennemi ; avance d'une case au hasard sans demi-tour.
    x, y = e["pos"]
    demi_tour = (-e["dir"][0], -e["dir"][1])
    libres = [d for d in DIRECTIONS if ok(grille, (x + d[0], y + d[1]))]
    choix = [d for d in libres if d != demi_tour] or libres
    if choix:
        e["dir"] = random.choice(choix)
        e["pos"] = (x + e["dir"][0], y + e["dir"][1])


def pas_ennemi(grille, e, joueur, rayon):
    # Reçoit la grille, un ennemi, le joueur, le rayon ; patrouille ou poursuit.
    chemin = bfs(grille, e["pos"], joueur, None)
    if chemin and len(chemin) - 1 <= rayon:
        e["etat"] = "poursuite"
        if len(chemin) > 1:
            e["dir"] = (chemin[1][0] - e["pos"][0], chemin[1][1] - e["pos"][1])
            e["pos"] = chemin[1]
    else:
        e["etat"] = "patrouille"
        patrouiller(grille, e)


def avancer_ennemis(S):
    # Reçoit l'état S ; fait avancer chaque ennemi d'un pas (patrouille si le joueur est au départ).
    rayon = NIVEAUX[S["niveau"]]["rayon"]
    for e in S["ennemis"]:
        if S["joueur"] == S["depart"]:
            patrouiller(S["grille"], e)
        else:
            pas_ennemi(S["grille"], e, S["joueur"], rayon)

def subir_degat(S):
    # Reçoit S ; consomme le bouclier s'il existe, sinon retire une vie.
    if S["bouclier"]:
        S["bouclier"] = False
    else:
        S["vies"] -= 1


def contacts(S, now):
    # Reçoit S et l'heure now (secondes) ; gère vies, bouclier, invincibilité.
    if now < S["invinc"]:
        return
    if any(e["pos"] == S["joueur"] for e in S["ennemis"]):
        subir_degat(S)
        S["joueur"] = S["depart"]
        S["pile"] = []
        S["invinc"] = now + DUREE_INVINC


def dessiner_ennemis(ecran, liste):
    # Reçoit l'écran et la liste d'ennemis ; dessine sans modifier l'état.
    police = pygame.font.SysFont(None, TAILLE_CASE)
    for e in liste:
        x, y = e["pos"]
        poursuite = e["etat"] == "poursuite"
        couleur = (220, 40, 40) if poursuite else (255, 150, 0)
        rect = pygame.Rect(x * TAILLE_CASE, y * TAILLE_CASE, TAILLE_CASE, TAILLE_CASE)
        pygame.draw.rect(ecran, couleur, rect)
        if poursuite:
            ecran.blit(police.render("!", True, (255, 255, 255)), rect.move(6, 2))


if __name__ == "__main__":
    # Test seul : petite grille en couloir (grille[y][x], position = (x, y)).
    from contrat import MUR, CHEMIN
    grille = [[MUR] * 22, [MUR] + [CHEMIN] * 20 + [MUR], [MUR] * 22]
    S = {"grille": grille, "depart": (1, 1), "joueur": (1, 1), "pile": [(2, 1)],
         "ennemis": [], "vies": 3, "bouclier": False, "invinc": 0}

    # Création : l'ennemi est à au moins 12 pas du départ.
    assert creer_ennemis(grille, (1, 1), 1)[0]["pos"][0] >= 13

    # Poursuite : joueur dans le rayon, l'ennemi se rapproche.
    proche = {"pos": (4, 1), "etat": "patrouille", "dir": (0, 0)}
    pas_ennemi(grille, proche, (1, 1), 5)
    assert proche["etat"] == "poursuite" and proche["pos"] == (3, 1)

    # Patrouille : joueur hors du rayon.
    loin = {"pos": (15, 1), "etat": "poursuite", "dir": (0, 0)}
    pas_ennemi(grille, loin, (1, 1), 5)
    assert loin["etat"] == "patrouille"

    # Contacts : une seule vie retirée, puis invincibilité de 2 s.
    S["ennemis"] = [{"pos": (1, 1), "etat": "poursuite", "dir": (0, 0)}]
    contacts(S, 10.0)
    assert S["vies"] == 2 and S["pile"] == []
    contacts(S, 11.0)
    assert S["vies"] == 2
    contacts(S, 12.5)
    assert S["vies"] == 1
    print("Tous les tests M4 passent")