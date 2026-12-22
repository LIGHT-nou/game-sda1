import random
from contrat import MUR, CHEMIN, LARGEUR, HAUTEUR, TAILLE_CASE
from outils import distances, bfs

DEPART = (1, 1)

def voisins_2_cases(pos, largeur, hauteur):
    """Recoit une position ; renvoie les voisins a deux cases dans la grille."""
    x, y = pos
    voisins = [(x, y - 2), (x, y + 2), (x - 2, y), (x + 2, y)]
    return [(nx, ny) for nx, ny in voisins
            if 0 < nx < largeur - 1 and 0 < ny < hauteur - 1]


def dfs(largeur, hauteur):
    """Recoit les dimensions ; renvoie un labyrinthe cree avec une pile (DFS)."""
    grille = [[MUR] * largeur for _ in range(hauteur)]
    grille[1][1] = CHEMIN
    pile = [DEPART]

    while pile:
        x, y = pile[-1]
        candidats = [(nx, ny) for nx, ny in voisins_2_cases((x, y), largeur, hauteur)
                     if grille[ny][nx] == MUR]

        if not candidats:
            pile.pop()
            continue

        nx, ny = random.choice(candidats)
        grille[(y + ny) // 2][(x + nx) // 2] = CHEMIN  # mur entre les deux cases
        grille[ny][nx] = CHEMIN
        pile.append((nx, ny))

    return grille


def murs_cassables(grille):
    """Recoit la grille ; renvoie les murs qui separent deux chemins en ligne droite."""
    resultat = []
    for y in range(1, len(grille) - 1):
        for x in range(1, len(grille[0]) - 1):
            horizontal = grille[y][x - 1] == CHEMIN and grille[y][x + 1] == CHEMIN
            vertical = grille[y - 1][x] == CHEMIN and grille[y + 1][x] == CHEMIN
            if grille[y][x] == MUR and (horizontal or vertical):
                resultat.append((x, y))
    return resultat


def casser_murs(grille, k=12):
    """Recoit la grille et k ; ouvre au plus k murs pour creer des boucles."""
    candidats = murs_cassables(grille)
    random.shuffle(candidats)
    for x, y in candidats[:k]:
        grille[y][x] = CHEMIN
    return grille


def trouver_porte(grille, depart, sortie):
    """Recoit grille, depart, sortie ; renvoie la case qui bloque la sortie."""
    chemin = bfs(grille, depart, sortie)

    # On part de la fin du chemin : la premiere case bloquante est la porte
    for case in reversed(chemin[:-1]):
        if sortie not in distances(grille, depart, case):
            return case

    return sortie


def generer(largeur=LARGEUR, hauteur=HAUTEUR):
    """Recoit les dimensions ; renvoie le dictionnaire du terrain (40 essais max)."""
    for _ in range(40):
        grille = casser_murs(dfs(largeur, hauteur), 12)

        dist = distances(grille, DEPART)
        sortie = max(dist, key=dist.get)                # sortie : case la plus loin
        porte = trouver_porte(grille, DEPART, sortie)   # porte : point d'etranglement
        zone_dist = distances(grille, DEPART, porte)    # zone : sans traverser la porte
        cases_cle = [pos for pos, d in zone_dist.items() if d >= 8]

        if len(zone_dist) >= 45 and cases_cle:
            return {
                "grille": grille,
                "depart": DEPART,
                "sortie": sortie,
                "porte": porte,
                "cle": random.choice(cases_cle),
                "zone": set(zone_dist),
            }

    raise RuntimeError("Impossible de generer un terrain valide apres 40 essais.")


def dessiner_monde(ecran, m):
    """Recoit l'ecran et le terrain ; dessine le labyrinthe et ses elements."""
    import pygame
    t = TAILLE_CASE

    for y, ligne in enumerate(m["grille"]):
        for x, case in enumerate(ligne):
            couleur = (35, 35, 45) if case == MUR else (235, 230, 210)
            pygame.draw.rect(ecran, couleur, (x * t, y * t, t, t))

    # (champ, couleur, forme) ; un champ a None (porte ouverte, cle prise) n'est pas dessine
    elements = [
        ("depart", (50, 120, 230), "rond"),
        ("sortie", (40, 180, 80), "carre"),
        ("porte", (130, 75, 35), "carre"),
        ("cle", (150, 60, 200), "rond"),
    ]
    for nom, couleur, forme in elements:
        if m[nom] is None:
            continue
        x, y = m[nom]
        if forme == "carre":
            pygame.draw.rect(ecran, couleur, (x * t, y * t, t, t))
        else:
            pygame.draw.circle(ecran, couleur, (x * t + t // 2, y * t + t // 2), t // 3)

