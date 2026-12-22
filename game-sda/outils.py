"""Outils communs : ok, distances, bfs. Une position est (x, y), on lit grille[y][x]."""
from collections import deque
from contrat import CHEMIN

DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]      # haut, droite, bas, gauche


def ok(grille, pos):
    # Reçoit la grille et (x, y), renvoie True si la case existe et est un chemin.
    x, y = pos
    return 0 <= y < len(grille) and 0 <= x < len(grille[0]) and grille[y][x] == CHEMIN


def distances(grille, source, bloquee=None):
    # Reçoit la grille, la source et une case bloquée, renvoie {case: distance depuis la source}.
    dist = {source: 0}
    file = deque([source])
    while file:
        x, y = file.popleft()
        for dx, dy in DIRS:
            voisin = (x + dx, y + dy)
            if ok(grille, voisin) and voisin != bloquee and voisin not in dist:
                dist[voisin] = dist[(x, y)] + 1
                file.append(voisin)
    return dist


def bfs(grille, a, b, bloquee=None):
    # Reçoit la grille, le départ a, la cible b et une case bloquée, renvoie le plus court chemin ([] si impossible).
    parent = {a: None}                          # parent[case] = case d'où l'on vient
    file = deque([a])
    while file and b not in parent:             # on s'arrête dès que la cible est trouvée
        x, y = file.popleft()
        for dx, dy in DIRS:
            voisin = (x + dx, y + dy)
            if ok(grille, voisin) and voisin != bloquee and voisin not in parent:
                parent[voisin] = (x, y)
                file.append(voisin)
    chemin = []
    case = b if b in parent else None           # on remonte de la cible jusqu'au départ
    while case is not None:
        chemin.append(case)
        case = parent[case]
    return chemin[::-1]
