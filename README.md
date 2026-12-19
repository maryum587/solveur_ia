# Mochi's Puzzle Garden — Solveur de casse-têtes (A*, BFS, Backtracking)

Mini-projet « Fondements de l'IA » — Sujet 4 : solveur de jeux de logique
(Taquin 8/15, Sudoku, Labyrinthe dynamique), avec volet éthique « Green AI ».

## Lancer le projet
Prérequis : Python 3.8 ou plus. **Aucune bibliothèque à installer** (bibliothèque standard uniquement).

    python app.py

Le navigateur s'ouvre sur http://localhost:8000 (Ctrl+C dans le terminal pour arrêter).
Tests automatiques :  `python tests/test_moteur.py`

## Organisation des fichiers
    app.py                  serveur web minimal (http.server) — point d'entrée
    api.py                  fait le lien interface <-> moteur, appelle les mesures
    moteur/
        recherche.py        A* et BFS GÉNÉRIQUES (ne connaissent aucun jeu)
        taquin.py           états, transitions, inversions, heuristiques, mélange
        sudoku.py           backtracking + heuristique MRV
        labyrinthe.py       labyrinthe dynamique (état = ligne, colonne, temps)
        metriques.py        temps, mémoire (tracemalloc), énergie estimée
    interface/              page web (HTML / CSS / JS) + polices locales
    tests/test_moteur.py    vérifications automatiques

Toute l'IA est en Python (dossier `moteur/`). Le JavaScript ne fait que de l'affichage.

## Correspondance avec la structure demandée par le prof
1. **Modélisation** : en-tête de `taquin.py`, `labyrinthe.py`, `sudoku.py` + onglet « Compare and theory » (section 1).
2. **Choix algorithmique** : `recherche.py` (f = g + h), heuristiques dans `taquin.py`, admissibilité (section 2-3 de l'onglet théorie).
3. **Implémentation & tests** : interface web avec lecture pas à pas, métriques, `tests/test_moteur.py`.
4. **Analyse critique & éthique** : onglet théorie, sections 4 (explosion combinatoire), 5 (énergie), 6 (limites, implications sociales).

## Les points à bien maîtriser pour l'oral
- **f(n) = g(n) + h(n)** : g = coût réel déjà payé (nombre de coups), h = estimation du reste. A* explore le plus petit f. Voir `a_etoile()`.
- **Manhattan** : somme des |Δligne| + |Δcolonne| de chaque tuile. **Euclidienne** : somme des √(Δligne² + Δcolonne²).
  Les deux sont **admissibles** (ne surestiment jamais) et **cohérentes**, donc A* reste **optimal**.
  h_euclid ≤ h_manhattan ≤ coût réel : Manhattan est plus informée, donc explore moins de nœuds.
- **BFS** = A* avec h = 0 : optimal aussi (coût 1 par coup), mais explore presque tout. Il atteint la limite de 200 000 nœuds sur la plupart des 15-puzzles.
- **Nœud exploré** = état sorti de la file et développé (compté dans `noeuds`). Le test du but se fait à la sortie de la file, pour A* comme pour BFS (comparaison équitable).
- **Résolubilité** (`est_resoluble`) : 3x3 -> inversions paires ; 4x4 -> inversions + ligne de la case vide depuis le bas (en partant de 1) impaires. Chaque coup conserve cette parité : seule la moitié des configurations est atteignable.
- **Mélange** : on part du but et on applique des coups légaux au hasard, donc l'état est toujours résoluble.
- **Labyrinthe dynamique** : le temps fait partie de l'état (ligne, colonne, t), car une case libre à t peut être occupée à t+1. Actions : 4 directions + attendre. On interdit aussi de « croiser » un obstacle (échange de cases). T_MAX = 60 garde l'espace d'états fini. Heuristiques admissibles : un coup ne déplace que d'une case.
- **Sudoku** : backtracking (essayer, annuler si impasse). **MRV** = on choisit la case vide avec le moins de candidats. Moins de nœuds, mais chaque nœud coûte plus cher (on parcourt toutes les cases vides) : le gain en temps n'est pas garanti.
- **Énergie estimée** (mJ) = 15 W × temps (ms). C'est une **estimation**, pas une mesure réelle : hypothèse d'un processeur à 15 W. Elle classe correctement les algorithmes car l'énergie suit le temps de calcul.
- **Mémoire** : pic relevé avec `tracemalloc` lors d'une seconde exécution (tracemalloc ralentit le programme, donc le temps est mesuré lors de la première).
- **Limite de sécurité** : 200 000 nœuds (`LIMITE_NOEUDS`). Si elle est atteinte, l'interface l'indique : c'est l'explosion combinatoire.

## Limites connues (à mentionner honnêtement)
- Énergie estimée par un modèle simple, pas mesurée au wattmètre ; Python ajoute un surcoût constant.
- Les mélanges « Hard » du 15-puzzle restent volontairement modérés (26 coups aléatoires) pour que A* réponde vite.
- Le Sudoku généré à partir d'une grille saisie peut avoir plusieurs solutions : on affiche la première trouvée.
