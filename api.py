"""
api.py
------
Fonctions appelées par le serveur web. Chacune reçoit un dictionnaire (le JSON
envoyé par l'interface) et retourne un dictionnaire (la réponse JSON).
Aucune logique de jeu ici : on appelle simplement le moteur et on mesure.
"""

from moteur import taquin, sudoku, labyrinthe
from moteur.metriques import mesurer

NOMS_ALGOS = {
    "astar_manhattan": "A* (Manhattan)",
    "astar_euclid": "A* (Euclidean)",
    "bfs": "BFS (uninformed)",
}
# Nombre de coups aléatoires du mélange selon la difficulté et la taille
COUPS_MELANGE = {3: {"easy": 10, "medium": 20, "hard": 40},
                 4: {"easy": 8, "medium": 16, "hard": 26}}


# ----------------------------- TAQUIN -----------------------------

def taquin_nouveau(d):
    """Mélange aléatoire résoluble."""
    n = int(d["taille"])
    etat = taquin.melanger(n, COUPS_MELANGE[n][d.get("difficulte", "medium")])
    return {"etat": list(etat)}


def taquin_verifier(d):
    """Vérifie une grille (permutation correcte ? résoluble ?) et compte les inversions."""
    n = int(d["taille"])
    etat = tuple(d["etat"])
    if not taquin.etat_valide(etat, n):
        return {"valide": False, "resoluble": False, "inversions": None,
                "message": "Invalid board: use each number from 0 to %d exactly once." % (n * n - 1)}
    inv = taquin.compter_inversions(etat)
    ok = taquin.est_resoluble(etat, n)
    return {"valide": True, "resoluble": ok, "inversions": inv,
            "message": "Solvable" if ok else "Unsolvable: parity rule fails"}


def taquin_resoudre(d):
    n = int(d["taille"])
    etat = tuple(d["etat"])
    verif = taquin_verifier(d)                       # TOUJOURS vérifier avant de chercher
    if not verif["valide"] or not verif["resoluble"]:
        return {"ok": False, "message": verif["message"]}
    resultat, metriques = mesurer(lambda: taquin.resoudre(etat, n, d["algo"]))
    resultat.update(metriques)
    resultat["ok"] = True
    return resultat


# ----------------------------- SUDOKU -----------------------------

def sudoku_exemple(d):
    return {"grille": sudoku.exemple(d["niveau"])}


def sudoku_resoudre(d):
    grille = d["grille"]
    if not sudoku.grille_valide(grille):
        return {"ok": False, "message": "Invalid grid: a digit is repeated in a row, column or box."}
    resultat, metriques = mesurer(lambda: sudoku.resoudre(grille, bool(d.get("mrv", True))))
    resultat.update(metriques)
    resultat["ok"] = True
    return resultat


# ----------------------------- LABYRINTHE -----------------------------

def labyrinthe_nouveau(d):
    return {"labyrinthe": labyrinthe.generer(int(d["graine"]))}


def labyrinthe_resoudre(d):
    resultat, metriques = mesurer(lambda: labyrinthe.resoudre(d["labyrinthe"], d["algo"]))
    resultat.update(metriques)
    resultat["ok"] = True
    return resultat


# ----------------------------- COMPARAISON -----------------------------

def comparer(d):
    """Lance les 3 algorithmes sur LE MÊME problème et renvoie un tableau de résultats."""
    lignes = []
    if d["jeu"] == "sudoku":
        grille = d["grille"]
        if not sudoku.grille_valide(grille):
            return {"ok": False, "message": "Invalid grid: a digit is repeated in a row, column or box."}
        for nom, mrv in [("Backtracking + MRV", True), ("Plain backtracking", False)]:
            r, m = mesurer(lambda: sudoku.resoudre(grille, mrv))
            lignes.append(_ligne(nom, r, m))
        return {"ok": True, "lignes": lignes, "unite": "cells filled"}

    for algo in ["astar_manhattan", "astar_euclid", "bfs"]:
        if d["jeu"] == "taquin":
            n, etat = int(d["taille"]), tuple(d["etat"])
            verif = taquin_verifier(d)
            if not verif["valide"] or not verif["resoluble"]:
                return {"ok": False, "message": verif["message"]}
            r, m = mesurer(lambda: taquin.resoudre(etat, n, algo))
        else:
            r, m = mesurer(lambda: labyrinthe.resoudre(d["labyrinthe"], algo))
        lignes.append(_ligne(NOMS_ALGOS[algo], r, m))
    return {"ok": True, "lignes": lignes, "unite": "moves"}


def _ligne(nom, resultat, metriques):
    """Une ligne du tableau de comparaison."""
    return {"nom": nom, "resolu": resultat["resolu"], "limite": resultat["limite_atteinte"],
            "longueur": resultat.get("longueur"), "noeuds": resultat["noeuds"],
            "temps_ms": metriques["temps_ms"], "memoire_ko": metriques["memoire_ko"],
            "energie_mj": metriques["energie_mj"]}


# Table "adresse web -> fonction" utilisée par app.py
ROUTES = {
    "/api/taquin/nouveau": taquin_nouveau,
    "/api/taquin/verifier": taquin_verifier,
    "/api/taquin/resoudre": taquin_resoudre,
    "/api/sudoku/exemple": sudoku_exemple,
    "/api/sudoku/resoudre": sudoku_resoudre,
    "/api/labyrinthe/nouveau": labyrinthe_nouveau,
    "/api/labyrinthe/resoudre": labyrinthe_resoudre,
    "/api/comparer": comparer,
}
