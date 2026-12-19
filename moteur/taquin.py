"""
taquin.py
---------
Taquin (8-Puzzle 3x3 et 15-Puzzle 4x4).

MODÉLISATION DE L'ESPACE D'ÉTATS
    • État      : tuple de n*n entiers lus ligne par ligne, 0 = case vide.
                  Exemple 3x3 : (1,2,3,4,5,6,7,8,0)
    • Actions   : glisser une tuile voisine de la case vide dans la case vide
                  (4 directions au maximum).
    • But       : (1,2,...,n*n-1, 0)
    • Coût      : 1 par déplacement.
"""

import math      # pour la racine carrée (distance euclidienne)
import random    # pour le mélange aléatoire

from moteur.recherche import a_etoile, bfs


# ----------------------------------------------------------------------
# 1) Outils de base : but, validation, résolubilité
# ----------------------------------------------------------------------

def etat_but(n):
    """Retourne l'état final : 1, 2, 3, ..., n*n-1, puis 0 (case vide en dernier)."""
    return tuple(range(1, n * n)) + (0,)


def etat_valide(etat, n):
    """Vrai si `etat` contient exactement les nombres 0 .. n*n-1, chacun une seule fois."""
    return len(etat) == n * n and sorted(etat) == list(range(n * n))


def compter_inversions(etat):
    """Compte les inversions : paires de tuiles (a, b) où a est AVANT b mais a > b.
    La case vide (0) est ignorée."""
    tuiles = [t for t in etat if t != 0]          # on enlève la case vide
    inversions = 0
    for i in range(len(tuiles)):                  # première tuile de la paire
        for j in range(i + 1, len(tuiles)):       # deuxième tuile, située après
            if tuiles[i] > tuiles[j]:             # elles sont dans le "mauvais" ordre
                inversions += 1
    return inversions


def est_resoluble(etat, n):
    """Teste si le taquin peut être résolu (règle de la parité des inversions).

    • n IMPAIR (3x3)  : résoluble  <=>  nombre d'inversions PAIR.
    • n PAIR   (4x4)  : résoluble  <=>  (inversions + ligne de la case vide
                        comptée depuis le BAS, en commençant à 1) est IMPAIR.

    Pourquoi ? Un déplacement change toujours la parité de la permutation
    (et déplace la case vide), donc la parité est un invariant : la moitié
    des configurations est impossible à atteindre depuis le but.
    """
    inversions = compter_inversions(etat)
    if n % 2 == 1:                                    # grille de taille impaire
        return inversions % 2 == 0
    ligne_vide = etat.index(0) // n                   # ligne de la case vide (0 = en haut)
    ligne_depuis_bas = n - ligne_vide                 # 1 = dernière ligne
    return (inversions + ligne_depuis_bas) % 2 == 1


# ----------------------------------------------------------------------
# 2) Transitions : quels états peut-on atteindre depuis un état ?
# ----------------------------------------------------------------------

# (décalage de ligne, décalage de colonne, direction vue du côté de la TUILE).
# Si la case vide "monte", c'est la tuile du dessus qui descend, etc.
DEPLACEMENTS = [(-1, 0, "down"), (1, 0, "up"), (0, -1, "right"), (0, 1, "left")]


def voisins(etat, n):
    """Retourne la liste des (action, nouvel_etat) possibles depuis `etat`."""
    resultats = []
    position_vide = etat.index(0)                     # où est la case vide ?
    ligne, colonne = divmod(position_vide, n)         # indice -> (ligne, colonne)
    for d_ligne, d_col, direction in DEPLACEMENTS:
        nl, nc = ligne + d_ligne, colonne + d_col     # case voisine de la case vide
        if 0 <= nl < n and 0 <= nc < n:               # est-elle dans la grille ?
            position_tuile = nl * n + nc              # (ligne, colonne) -> indice
            tuile = etat[position_tuile]              # numéro de la tuile qui va glisser
            nouvel_etat = list(etat)                  # on copie (les tuples sont immuables)
            nouvel_etat[position_vide] = tuile        # la tuile va dans la case vide
            nouvel_etat[position_tuile] = 0           # son ancienne place devient vide
            action = "Tile %d slides %s" % (tuile, direction)
            resultats.append((action, tuple(nouvel_etat)))
    return resultats


# ----------------------------------------------------------------------
# 3) Heuristiques : h(n) = estimation du nombre de coups restants
# ----------------------------------------------------------------------

def distance_manhattan(etat, n):
    """h_manhattan(n) = somme, pour chaque tuile, de |ligne - ligne_but| + |col - col_but|.

    ADMISSIBLE : une tuile ne bouge que d'une case à la fois (horizontale ou
    verticale), donc elle a besoin d'au moins cette distance en coups.
    On ne surestime jamais le vrai coût."""
    total = 0
    for position, tuile in enumerate(etat):
        if tuile != 0:                                    # la case vide ne compte pas
            ligne, col = divmod(position, n)              # où elle est
            ligne_but, col_but = divmod(tuile - 1, n)     # où elle devrait être
            total += abs(ligne - ligne_but) + abs(col - col_but)
    return total


def distance_euclidienne(etat, n):
    """h_euclid(n) = somme, pour chaque tuile, de sqrt((ligne - ligne_but)² + (col - col_but)²).

    ADMISSIBLE aussi : la ligne droite est toujours plus courte (ou égale) que
    le chemin en "L" de Manhattan, donc h_euclid <= h_manhattan <= coût réel.
    Mais elle est MOINS INFORMÉE (valeurs plus petites) : A* explore plus de nœuds."""
    total = 0.0
    for position, tuile in enumerate(etat):
        if tuile != 0:
            ligne, col = divmod(position, n)
            ligne_but, col_but = divmod(tuile - 1, n)
            total += math.sqrt((ligne - ligne_but) ** 2 + (col - col_but) ** 2)
    return total


# ----------------------------------------------------------------------
# 4) Mélange aléatoire garanti résoluble
# ----------------------------------------------------------------------

def melanger(n, nb_coups):
    """Part du but et applique `nb_coups` déplacements légaux au hasard.

    Comme chaque déplacement est légal, l'état obtenu est TOUJOURS résoluble
    (on peut refaire les mêmes coups à l'envers). On évite de défaire
    immédiatement le coup précédent pour que le mélange soit efficace."""
    while True:
        etat = etat_but(n)
        precedent = None                                  # état d'avant (pour ne pas revenir en arrière)
        for _ in range(nb_coups):
            choix = [e for _, e in voisins(etat, n) if e != precedent]
            precedent = etat
            etat = random.choice(choix)
        if etat != etat_but(n):                           # on refuse de retomber sur le but
            return etat


# ----------------------------------------------------------------------
# 5) Résolution
# ----------------------------------------------------------------------

def resoudre(etat, n, algo):
    """Résout le taquin depuis `etat`.

    algo : "astar_manhattan", "astar_euclid" ou "bfs".
    Retourne un dictionnaire prêt à être envoyé à l'interface."""
    but = etat_but(n)

    def est_but(e):                                   # fonction de test d'objectif
        return e == but

    def vois(e):                                      # fonction de transitions
        return voisins(e, n)

    if algo == "astar_manhattan":
        h = lambda e: distance_manhattan(e, n)
        recherche = a_etoile(etat, est_but, vois, h)
    elif algo == "astar_euclid":
        h = lambda e: distance_euclidienne(e, n)
        recherche = a_etoile(etat, est_but, vois, h)
    elif algo == "bfs":
        h = None
        recherche = bfs(etat, est_but, vois)
    else:
        raise ValueError("Unknown algorithm: %s" % algo)

    resultat = {"noeuds": recherche["noeuds"], "limite_atteinte": recherche["limite_atteinte"],
                "resolu": recherche["chemin"] is not None}

    if recherche["chemin"] is not None:
        chemin = recherche["chemin"]
        resultat["etats"] = [list(e) for e in chemin]            # tuples -> listes (JSON)
        resultat["actions"] = recherche["actions"]
        resultat["longueur"] = len(chemin) - 1                   # nombre de déplacements
        # Détail g, h, f pour chaque état du chemin (affiché dans l'interface)
        details = []
        for g, e in enumerate(chemin):                           # g = position dans le chemin
            if h is None:
                details.append({"g": g, "h": None, "f": None})   # BFS : pas d'heuristique
            else:
                hn = h(e)
                details.append({"g": g, "h": round(hn, 2), "f": round(g + hn, 2)})  # f = g + h
        resultat["details"] = details
    return resultat
