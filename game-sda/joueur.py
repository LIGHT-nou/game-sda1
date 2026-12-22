"""M2 - joueur.py : déplacement, retour arrière, règles de victoire et de défaite."""
import pygame
from contrat import MUR, CHEMIN, TAILLE_CASE
from outils import ok

JEU = "JEU"
VICTOIRE = "VICTOIRE"
DEFAITE = "DEFAITE"
COULEUR_JOUEUR = (47, 107, 255)


def deplacer(S, dx, dy):
    # Reçoit S et une direction (dx, dy), renvoie True si le pas est accepté.
    case = (S["joueur"][0] + dx, S["joueur"][1] + dy)
    if S["etat"] != JEU or not ok(S["grille"], case):
        return False                        # partie finie ou mur
    if case == S["porte"] and not S["aCle"]:
        return False                        # porte fermée : refus sans clé
    S["pile"].append(S["joueur"])           # on garde l'ancienne position
    S["joueur"] = case
    if case == S["porte"]:
        S["porte"] = None                   # avec la clé, la porte disparaît
    if case == S["cle"]:
        S["cle"] = None                     # on ramasse la clé
        S["aCle"] = True
    return True


def annuler(S):
    # Reçoit S, renvoie True si le joueur revient d'un pas (3 fois par partie).
    if S["etat"] != JEU or S["annul"] == 0 or len(S["pile"]) == 0:
        return False
    S["joueur"] = S["pile"].pop()
    S["annul"] = S["annul"] - 1
    return True


def regles(S):
    # Reçoit S, ne renvoie rien ; seule fonction qui change S["etat"].
    if S["etat"] != JEU:
        return
    if S["vies"] <= 0:
        S["etat"] = DEFAITE
    elif S["joueur"] == S["sortie"] and len(S["objets"]) == 0:
        S["etat"] = VICTOIRE


def dessiner_joueur(ecran, pos, invinc):
    # Reçoit l'écran, la position et la fin d'invincibilité (en secondes), ne renvoie rien.
    heure = pygame.time.get_ticks() / 1000
    if heure < invinc and int(heure * 1000) // 150 % 2 == 1:
        return                              # le joueur clignote pendant l'invincibilité
    x = pos[0] * TAILLE_CASE + 5
    y = pos[1] * TAILLE_CASE + 5
    pygame.draw.rect(ecran, COULEUR_JOUEUR, (x, y, TAILLE_CASE - 10, TAILLE_CASE - 10))
