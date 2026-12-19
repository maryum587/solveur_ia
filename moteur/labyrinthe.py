"""
labyrinthe.py
-------------
Labyrinthe DYNAMIQUE : des obstacles se déplacent pendant que l'agent avance.

MODÉLISATION DE L'ESPACE D'ÉTATS
    • État     : (ligne, colonne, temps)  -> le temps fait partie de l'état,
                 car une case libre à t=3 peut être bloquée à t=4.
    • Actions  : Up, Down, Left, Right, Wait (attendre sur place) ; chaque action coûte 1
                 et fait avancer le temps de 1.
    • Interdit : traverser un mur, entrer dans une case occupée par un obstacle
                 à l'instant suivant, ou "croiser" un obstacle (échanger les cases).
    • But      : atteindre la case d'arrivée (à n'importe quel instant <= T_MAX).

Les obstacles font des allers-retours sur un trajet fixe : leur position à
l'instant t est donc prévisible, et l'agent peut planifier en connaissance de cause.
"""

import math
import random

from moteur.recherche import a_etoile, bfs

HAUTEUR, LARGEUR = 10, 12      # taille du labyrinthe généré
T_MAX = 60                     # on limite le temps pour garder un espace d'états fini
NB_OBSTACLES = 3

# (décalage ligne, décalage colonne, nom de l'action)
ACTIONS = [(-1, 0, "Up"), (1, 0, "Down"), (0, -1, "Left"), (0, 1, "Right"), (0, 0, "Wait")]


def position_obstacle(trajet, t):
    """Position d'un obstacle à l'instant t : il va jusqu'au bout du trajet puis revient.

    Exemple, trajet de 3 cases [A, B, C] : A, B, C, B, A, B, C, ... (période = 4)."""
    longueur = len(trajet)
    if longueur == 1:
        return tuple(trajet[0])
    periode = 2 * (longueur - 1)         # temps pour faire un aller-retour complet
    i = t % periode                      # où en est-on dans la période ?
    if i >= longueur:                    # on est sur le chemin du RETOUR
        i = periode - i
    return tuple(trajet[i])


def positions_a_chaque_instant(laby):
    """Table positions[t] = liste des positions de tous les obstacles à l'instant t."""
    return [[position_obstacle(o["trajet"], t) for o in laby["obstacles"]]
            for t in range(T_MAX + 2)]


# ----------------------------------------------------------------------
# Génération d'un labyrinthe aléatoire (toujours vérifié résoluble)
# ----------------------------------------------------------------------

def _essayer_generer(rng):
    """Une tentative : murs aléatoires + obstacles mobiles."""
    grille = [["#" if rng.random() < 0.18 else "." for _ in range(LARGEUR)] for _ in range(HAUTEUR)]
    depart, arrivee = (0, 0), (HAUTEUR - 1, LARGEUR - 1)
    grille[0][0] = grille[HAUTEUR - 1][LARGEUR - 1] = "."      # départ et arrivée toujours libres
    obstacles = []
    essais = 0
    while len(obstacles) < NB_OBSTACLES and essais < 200:
        essais += 1
        longueur = rng.randint(3, 5)                           # longueur du trajet de patrouille
        horizontal = rng.random() < 0.5
        r = rng.randrange(HAUTEUR)
        c = rng.randrange(LARGEUR)
        if horizontal:
            trajet = [(r, c + k) for k in range(longueur)]
        else:
            trajet = [(r + k, c) for k in range(longueur)]
        dans_grille = all(0 <= a < HAUTEUR and 0 <= b < LARGEUR for a, b in trajet)
        if dans_grille and all(grille[a][b] == "." for a, b in trajet) \
                and depart not in trajet and arrivee not in trajet:
            obstacles.append({"trajet": [list(p) for p in trajet]})
    return {"grille": ["".join(ligne) for ligne in grille], "depart": list(depart),
            "arrivee": list(arrivee), "obstacles": obstacles}


def generer(graine):
    """Génère un labyrinthe à partir d'une graine ; recommence tant qu'il n'est pas résoluble."""
    rng = random.Random(graine)
    for _ in range(300):
        laby = _essayer_generer(rng)
        if len(laby["obstacles"]) == NB_OBSTACLES and resoudre(laby, "bfs")["resolu"]:
            return laby
    # Plan B (très improbable) : labyrinthe sans mur
    return {"grille": ["." * LARGEUR for _ in range(HAUTEUR)], "depart": [0, 0],
            "arrivee": [HAUTEUR - 1, LARGEUR - 1], "obstacles": []}


# ----------------------------------------------------------------------
# Résolution
# ----------------------------------------------------------------------

def resoudre(laby, algo):
    """Résout le labyrinthe dynamique avec A* (Manhattan / Euclid) ou BFS."""
    grille = laby["grille"]
    arrivee = tuple(laby["arrivee"])
    depart = (laby["depart"][0], laby["depart"][1], 0)         # état initial : (ligne, col, t=0)
    positions = positions_a_chaque_instant(laby)               # où sont les obstacles à chaque instant

    def est_but(etat):
        return (etat[0], etat[1]) == arrivee                   # on ignore le temps pour le but

    def voisins(etat):
        ligne, col, t = etat
        if t >= T_MAX:                                         # fin du temps : plus de transition
            return []
        resultats = []
        occupees_apres = positions[t + 1]                      # obstacles à l'instant t+1
        occupees_avant = positions[t]                          # obstacles à l'instant t
        for d_l, d_c, nom in ACTIONS:
            nl, nc = ligne + d_l, col + d_c                    # case visée
            if not (0 <= nl < HAUTEUR and 0 <= nc < LARGEUR):  # hors de la grille
                continue
            if grille[nl][nc] == "#":                          # mur
                continue
            if (nl, nc) in occupees_apres:                     # un obstacle sera là à t+1
                continue
            croisement = False                                 # échange de cases avec un obstacle ?
            for avant, apres in zip(occupees_avant, occupees_apres):
                if avant == (nl, nc) and apres == (ligne, col):
                    croisement = True
            if croisement:
                continue
            resultats.append((nom, (nl, nc, t + 1)))           # transition valide ; t augmente de 1
        return resultats

    # Heuristiques : distance jusqu'à l'arrivée (on ignore murs et obstacles).
    # Elles sont admissibles car l'agent ne fait qu'une case orthogonale par coup.
    def h_manhattan(etat):
        return abs(etat[0] - arrivee[0]) + abs(etat[1] - arrivee[1])

    def h_euclid(etat):
        return math.sqrt((etat[0] - arrivee[0]) ** 2 + (etat[1] - arrivee[1]) ** 2)

    if algo == "astar_manhattan":
        h = h_manhattan
        recherche = a_etoile(depart, est_but, voisins, h)
    elif algo == "astar_euclid":
        h = h_euclid
        recherche = a_etoile(depart, est_but, voisins, h)
    elif algo == "bfs":
        h = None
        recherche = bfs(depart, est_but, voisins)
    else:
        raise ValueError("Unknown algorithm: %s" % algo)

    resultat = {"noeuds": recherche["noeuds"], "limite_atteinte": recherche["limite_atteinte"],
                "resolu": recherche["chemin"] is not None}
    if recherche["chemin"] is not None:
        chemin = recherche["chemin"]
        resultat["agent"] = [[e[0], e[1]] for e in chemin]                      # position de l'agent à chaque pas
        resultat["obstacles_par_pas"] = [[list(p) for p in positions[e[2]]] for e in chemin]
        resultat["actions"] = recherche["actions"]
        resultat["longueur"] = len(chemin) - 1
        details = []
        for g, e in enumerate(chemin):
            if h is None:
                details.append({"g": g, "h": None, "f": None})
            else:
                details.append({"g": g, "h": round(h(e), 2), "f": round(g + h(e), 2)})   # f = g + h
        resultat["details"] = details
    return resultat
