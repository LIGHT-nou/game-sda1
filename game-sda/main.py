"""M2 - main.py : enchaîne M1, M3, M4 et M2. Aucune règle de jeu ici, seulement l'ordre des appels."""
import pygame
import terrain, collecte, ennemis, joueur
from contrat import LARGEUR, HAUTEUR, TAILLE_CASE, NIVEAUX

TICK = pygame.USEREVENT + 1                 # minuteur des ennemis
CHRONO = pygame.USEREVENT + 2               # minuteur du temps (1 seconde)
CHOIX_NIVEAU = {pygame.K_f: "facile", pygame.K_n: "normal", pygame.K_d: "difficile"}   # touches F, N, D
TOUCHES = {pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1), pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0)}


def lancer(niveau):
    # Reçoit le niveau, renvoie l'état S : M1 le monde, M3 les objets, M4 les ennemis, M2 le joueur.
    r = NIVEAUX[niveau]
    S = terrain.generer(LARGEUR, HAUTEUR)                                                   # M1
    interdits = {S["depart"], S["sortie"], S["cle"]}
    S["objets"] = collecte.placer_objets(S["zone"], interdits, r["pieces"])                 # M3
    S["bonus"] = collecte.placer_bonus(S["zone"], interdits | S["objets"], r["bonus"])      # M3
    S["ennemis"] = ennemis.creer_ennemis(S["grille"], S["depart"], r["ennemis"])            # M4
    S.update(niveau=niveau, total=len(S["objets"]), vies=r["vies"], invinc=0, bouclier=False,
             joueur=S["depart"], pile=[], annul=3, aCle=False, etat=joueur.JEU, temps=0, score=0)  # M2
    pygame.time.set_timer(TICK, r["vitesse"])       # un seul minuteur pour les ennemis
    return S


def verifier(S):
    # Reçoit S ; M4 applique les contacts, puis M2 vérifie victoire et défaite (dans cet ordre).
    ennemis.contacts(S, pygame.time.get_ticks() / 1000)
    joueur.regles(S)


def traiter_touche(S, touche):
    # Reçoit S et une touche, renvoie S (une nouvelle partie si on rejoue).
    if touche in TOUCHES and joueur.deplacer(S, *TOUCHES[touche]):     # M2 ; si le pas est accepté :
        collecte.collecter(S)                                          # M3
        verifier(S)                                                    # M4 puis M2
    elif touche == pygame.K_BACKSPACE:
        joueur.annuler(S)
    elif touche in CHOIX_NIVEAU:
        return lancer(CHOIX_NIVEAU[touche])          # le joueur choisit le niveau : nouvelle partie
    elif touche == pygame.K_RETURN and S["etat"] != joueur.JEU:
        return lancer(S["niveau"])
    return S


def traiter_evenement(S, evenement):
    # Reçoit S et un événement pygame, renvoie S.
    jeu = S["etat"] == joueur.JEU
    if evenement.type == TICK and jeu:
        ennemis.avancer_ennemis(S)                  # M4
        verifier(S)
    elif evenement.type == TICK:
        pygame.time.set_timer(TICK, 0)              # fin de partie : on annule le minuteur
    elif evenement.type == CHRONO and jeu:
        S["temps"] += 1
    elif evenement.type == pygame.KEYDOWN:
        return traiter_touche(S, evenement.key)
    return S


def dessiner_victoire(ecran, S):
    # Reçoit l'écran et S ; remplace le jeu par un écran de victoire (ne modifie pas S).
    ecran.fill((30, 40, 70))                                                          # fond bleu nuit
    pygame.draw.rect(ecran, (255, 255, 255), (95, 130, 440, 380), border_radius=24)   # carte blanche
    pygame.draw.rect(ecran, (40, 160, 80), (195, 400, 240, 55), border_radius=14)     # bouton vert
    textes = [("VICTOIRE !", 84, (40, 160, 80), 200),
              ("Score final : %d" % collecte.score_final(S), 50, (40, 40, 50), 275),
              ("Temps : %d s     Vies : %d" % (S["temps"], S["vies"]), 36, (90, 90, 100), 335),
              ("Entrée : rejouer", 34, (255, 255, 255), 428)]
    for texte, taille, couleur, y in textes:
        image = pygame.font.Font(None, taille).render(texte, True, couleur)
        ecran.blit(image, image.get_rect(center=(315, y)))                            # 315 = milieu de la fenêtre


def main():
    # Ne reçoit rien ; ouvre la fenêtre et répète la boucle de jeu.
    pygame.init()
    ecran = pygame.display.set_mode((LARGEUR * TAILLE_CASE, HAUTEUR * TAILLE_CASE))
    pygame.time.set_timer(CHRONO, 1000)
    S = lancer("normal")                            # "facile", "normal" ou "difficile"
    while True:
        for evenement in pygame.event.get():
            if evenement.type == pygame.QUIT:
                return
            S = traiter_evenement(S, evenement)
        if S["etat"] == joueur.VICTOIRE:
            dessiner_victoire(ecran, S)             # écran de victoire à la place du jeu
        else:
            terrain.dessiner_monde(ecran, S)        # dessin : M1, M3, M4, puis le joueur au-dessus
            collecte.dessiner_collecte(ecran, S)
            ennemis.dessiner_ennemis(ecran, S["ennemis"])
            joueur.dessiner_joueur(ecran, S["joueur"], S["invinc"])
        texte = "%s | Vies %d | Score %d | %s" % (S["niveau"], S["vies"], S["score"], S["etat"])
        if S["etat"] == joueur.VICTOIRE:
            texte += " | Score final %d" % collecte.score_final(S)
        pygame.display.set_caption(texte + "   [F facile, N normal, D difficile]")
        pygame.display.flip()
        pygame.time.Clock().tick(30)


if __name__ == "__main__":
    main()