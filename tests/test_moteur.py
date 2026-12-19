"""
test_moteur.py : vérifications automatiques du moteur.
Lancement (depuis le dossier du projet) :   python tests/test_moteur.py
Chaque ligne `assert` plante avec une erreur si la condition est fausse.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from moteur import taquin, sudoku, labyrinthe


def test_resolubilite():
    assert taquin.est_resoluble(taquin.etat_but(3), 3)                      # le but est résoluble
    assert taquin.est_resoluble(taquin.etat_but(4), 4)
    assert not taquin.est_resoluble((1, 2, 3, 4, 5, 6, 8, 7, 0), 3)         # deux tuiles échangées : impossible
    assert not taquin.est_resoluble((1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 14, 0), 4)
    assert taquin.compter_inversions((8, 1, 2, 0, 4, 3, 7, 6, 5)) == 11


def test_melange_toujours_resoluble():
    for n in (3, 4):
        for _ in range(20):
            assert taquin.est_resoluble(taquin.melanger(n, 20), n)


def test_heuristiques():
    but = taquin.etat_but(3)
    assert taquin.distance_manhattan(but, 3) == 0
    # Une seule tuile à une case de sa place : Manhattan = 1, Euclid = 1.0
    un_coup = (1, 2, 3, 4, 5, 6, 7, 0, 8)
    assert taquin.distance_manhattan(un_coup, 3) == 1
    assert abs(taquin.distance_euclidienne(un_coup, 3) - 1.0) < 1e-9


def test_algorithmes_donnent_la_meme_longueur():
    """A* (Manhattan), A* (Euclid) et BFS sont tous optimaux : même longueur de solution."""
    for _ in range(5):
        etat = taquin.melanger(3, 25)
        longueurs = [taquin.resoudre(etat, 3, a)["longueur"]
                     for a in ("astar_manhattan", "astar_euclid", "bfs")]
        assert longueurs[0] == longueurs[1] == longueurs[2]


def test_astar_explore_moins_que_bfs():
    etat = taquin.melanger(3, 30)
    n_astar = taquin.resoudre(etat, 3, "astar_manhattan")["noeuds"]
    n_bfs = taquin.resoudre(etat, 3, "bfs")["noeuds"]
    assert n_astar <= n_bfs


def test_sudoku():
    for niveau in ("easy", "medium", "hard"):
        grille = sudoku.exemple(niveau)
        assert sudoku.grille_valide(grille)
        r = sudoku.resoudre(grille, True)
        assert r["resolu"]
        for ligne in r["grille"]:                           # chaque ligne contient 1..9
            assert sorted(ligne) == list(range(1, 10))
    mauvaise = sudoku.exemple("easy")
    mauvaise[0][2] = 5                                      # deux 5 dans la première ligne
    assert not sudoku.grille_valide(mauvaise)


def test_labyrinthe():
    laby = labyrinthe.generer(1)
    longueurs = [labyrinthe.resoudre(laby, a)["longueur"]
                 for a in ("astar_manhattan", "astar_euclid", "bfs")]
    assert longueurs[0] == longueurs[1] == longueurs[2]
    # Les obstacles font bien des allers-retours : A, B, C, B, A ...
    assert labyrinthe.position_obstacle([(0, 0), (0, 1), (0, 2)], 3) == (0, 1)
    assert labyrinthe.position_obstacle([(0, 0), (0, 1), (0, 2)], 4) == (0, 0)


if __name__ == "__main__":
    for nom, fonction in sorted(globals().items()):
        if nom.startswith("test_"):
            fonction()
            print("OK  ", nom)
    print("Tous les tests sont passés.")
