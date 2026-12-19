"""
sudoku.py
---------
Sudoku résolu par BACKTRACKING (retour arrière), avec l'heuristique MRV.

MODÉLISATION
    • État    : grille 9x9 partiellement remplie (0 = case vide).
    • Action  : placer un chiffre 1..9 dans une case vide.
    • Contrainte : pas de doublon dans une ligne, une colonne ou un bloc 3x3.
    • But     : toutes les cases remplies en respectant les contraintes.

MRV (Minimum Remaining Values) : on choisit TOUJOURS la case vide qui a le
moins de chiffres possibles. Si une case n'a qu'un seul candidat, on la remplit
tout de suite ; si elle n'en a aucun, on détecte l'impasse immédiatement.
"""

LIMITE_ESSAIS = 300000     # sécurité contre les recherches trop longues

# Quelques grilles d'exemple (0 = case vide). Chaque ligne = une ligne du Sudoku.
EXEMPLES = {
    "easy": [
        "530070000", "600195000", "098000060",
        "800060003", "400803001", "700020006",
        "060000280", "000419005", "000080079"],
    "medium": [
        "009000000", "080605020", "501078000",
        "000000700", "706040102", "004000000",
        "000720903", "090301080", "000000600"],
    "hard": [
        "800000000", "003600000", "070090200",
        "050007000", "000045700", "000100030",
        "001000068", "008500010", "090000400"],
}


def exemple(niveau):
    """Retourne une grille d'exemple sous forme de liste de listes d'entiers."""
    return [[int(c) for c in ligne] for ligne in EXEMPLES[niveau]]


def candidats(grille, ligne, col):
    """Chiffres encore possibles pour la case (ligne, col)."""
    utilises = set(grille[ligne])                                   # chiffres de la ligne
    utilises |= {grille[r][col] for r in range(9)}                  # ... de la colonne
    r0, c0 = 3 * (ligne // 3), 3 * (col // 3)                       # coin haut-gauche du bloc 3x3
    for r in range(r0, r0 + 3):
        for c in range(c0, c0 + 3):
            utilises.add(grille[r][c])                              # ... du bloc
    return [v for v in range(1, 10) if v not in utilises]           # ceux qui restent


def grille_valide(grille):
    """Vérifie la grille de départ : tailles correctes, valeurs 0..9, aucun doublon."""
    if len(grille) != 9 or any(len(l) != 9 for l in grille):
        return False
    for r in range(9):
        for c in range(9):
            v = grille[r][c]
            if not isinstance(v, int) or v < 0 or v > 9:
                return False
            if v != 0:
                grille[r][c] = 0                                    # on retire la valeur...
                possible = v in candidats(grille, r, c)             # ... et on regarde si elle est permise
                grille[r][c] = v                                    # ... puis on la remet
                if not possible:
                    return False                                    # doublon détecté
    return True


def choisir_case(grille, avec_mrv):
    """Choisit la prochaine case vide à remplir.

    Retourne (ligne, col, liste_de_candidats) ou None s'il n'y a plus de case vide.
    • Sans MRV : première case vide trouvée (ordre de lecture).
    • Avec MRV : case vide ayant le MOINS de candidats."""
    meilleure = None
    for r in range(9):
        for c in range(9):
            if grille[r][c] == 0:
                cands = candidats(grille, r, c)
                if not avec_mrv:
                    return (r, c, cands)                            # la première suffit
                if meilleure is None or len(cands) < len(meilleure[2]):
                    meilleure = (r, c, cands)                       # nouvelle case "la plus contrainte"
                    if len(cands) <= 1:                             # impossible de faire mieux
                        return meilleure
    return meilleure


def resoudre(grille_depart, avec_mrv=True, limite=LIMITE_ESSAIS):
    """Résout le Sudoku par backtracking. Retourne un dictionnaire de résultats."""
    grille = [ligne[:] for ligne in grille_depart]     # copie : on ne modifie pas l'original
    ordre = []                                         # placements du chemin final (l, c, valeur)
    stats = {"essais": 0, "retours": 0, "limite": False}

    def backtrack():
        choix = choisir_case(grille, avec_mrv)         # quelle case remplir maintenant ?
        if choix is None:                              # plus de case vide : grille complète !
            return True
        ligne, col, cands = choix
        for valeur in cands:                           # on essaie chaque chiffre possible
            stats["essais"] += 1                       # un "nœud" = une valeur essayée
            if stats["essais"] > limite:               # trop long : on abandonne
                stats["limite"] = True
                return False
            grille[ligne][col] = valeur                # on place le chiffre
            ordre.append([ligne, col, valeur])
            if backtrack():                            # on continue avec la case suivante
                return True
            grille[ligne][col] = 0                     # impasse : on ANNULE (retour arrière)
            ordre.pop()
            stats["retours"] += 1
            if stats["limite"]:
                return False
        return False                                   # aucun chiffre ne marche ici

    resolu = backtrack()
    return {"resolu": resolu, "grille": grille if resolu else None,
            "placements": ordre if resolu else [],
            "longueur": len(ordre) if resolu else 0,
            "noeuds": stats["essais"], "retours": stats["retours"],
            "limite_atteinte": stats["limite"]}
