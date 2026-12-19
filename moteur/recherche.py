"""
recherche.py
------------
Deux algorithmes de recherche GÉNÉRIQUES, qui ne connaissent aucun jeu :
    • a_etoile : recherche informée (utilise une heuristique h)
    • bfs      : recherche non informée (parcours en largeur)

Ils fonctionnent avec n'importe quel problème décrit par 3 petites fonctions :
    est_but(etat)  -> True si l'état est l'objectif
    voisins(etat)  -> liste de (action, nouvel_etat)   (les transitions)
    heuristique(etat) -> estimation h(n) du coût restant (A* seulement)

Chaque action coûte 1, donc g(n) = nombre de déplacements depuis le départ.
"""

import heapq                      # file de priorité (le plus petit f en premier)
from collections import deque     # file FIFO rapide pour le BFS

# Sécurité : on arrête la recherche après ce nombre de nœuds explorés
# (pour éviter de bloquer l'ordinateur à cause de l'explosion combinatoire).
LIMITE_NOEUDS = 200000


def reconstruire_chemin(parents, etat_final):
    """Remonte les parents depuis l'état final jusqu'au départ.

    parents[etat] = (action_utilisee, etat_precedent)
    Retourne (liste_des_etats, liste_des_actions) dans l'ordre départ -> but.
    """
    etats = []                              # états du chemin (à l'envers pour l'instant)
    actions = []                            # actions du chemin (à l'envers aussi)
    etat = etat_final                       # on part de la fin
    while etat is not None:                 # le départ a pour parent None
        action, precedent = parents[etat]   # on lit comment on est arrivé ici
        etats.append(etat)                  # on mémorise l'état
        if action is not None:              # le départ n'a pas d'action
            actions.append(action)
        etat = precedent                    # on recule d'un cran
    etats.reverse()                         # on remet dans le bon sens
    actions.reverse()
    return etats, actions


def a_etoile(depart, est_but, voisins, heuristique, limite=LIMITE_NOEUDS):
    """Recherche A*.

    On explore toujours le nœud qui a le plus petit
        f(n) = g(n) + h(n)
    avec  g(n) = coût réel du départ jusqu'à n
          h(n) = estimation (heuristique) du coût de n jusqu'au but
    """
    g = {depart: 0}                         # g[etat] = meilleur coût connu depuis le départ
    parents = {depart: (None, None)}        # pour reconstruire la solution à la fin
    h_depart = heuristique(depart)          # h du nœud de départ
    compteur = 0                            # sert à départager deux nœuds de même f
    # La frontière contient des tuples (f, h, compteur, etat).
    # heapq trie sur le 1er élément (f), puis sur h (on préfère le plus proche du but).
    frontiere = [(0 + h_depart, h_depart, compteur, depart)]   # f(départ) = 0 + h
    fermes = set()                          # états déjà explorés (déjà "développés")
    noeuds = 0                              # nombre de nœuds explorés

    while frontiere:                        # tant qu'il reste des nœuds à explorer
        f, h, _, etat = heapq.heappop(frontiere)   # on prend le nœud de plus petit f
        if etat in fermes:                  # doublon obsolète dans la file : on l'ignore
            continue
        fermes.add(etat)                    # on marque l'état comme exploré
        noeuds += 1                         # un nœud de plus exploré

        if est_but(etat):                   # test d'objectif
            chemin, actions = reconstruire_chemin(parents, etat)
            return {"chemin": chemin, "actions": actions,
                    "noeuds": noeuds, "limite_atteinte": False}

        if noeuds >= limite:                # trop de nœuds : on abandonne proprement
            return {"chemin": None, "actions": [], "noeuds": noeuds, "limite_atteinte": True}

        for action, suivant in voisins(etat):       # pour chaque transition possible
            nouveau_g = g[etat] + 1                 # g(suivant) = g(état) + coût (=1)
            if suivant not in g or nouveau_g < g[suivant]:   # nouveau chemin meilleur ?
                g[suivant] = nouveau_g
                parents[suivant] = (action, etat)
                h_suivant = heuristique(suivant)    # h(suivant)
                f_suivant = nouveau_g + h_suivant   # f(n) = g(n) + h(n)
                compteur += 1
                heapq.heappush(frontiere, (f_suivant, h_suivant, compteur, suivant))

    # La frontière est vide : tout l'espace atteignable a été exploré, pas de solution.
    return {"chemin": None, "actions": [], "noeuds": noeuds, "limite_atteinte": False}


def bfs(depart, est_but, voisins, limite=LIMITE_NOEUDS):
    """Parcours en largeur (Breadth-First Search) : recherche NON informée.

    On explore les états niveau par niveau (d'abord à 1 coup, puis 2 coups...).
    Aucune heuristique : c'est comme A* avec h(n) = 0 et une simple file FIFO.
    Le résultat est optimal (coût uniforme) mais on explore énormément d'états.
    """
    parents = {depart: (None, None)}        # sert aussi d'ensemble des états déjà vus
    file = deque([depart])                  # file FIFO : premier arrivé, premier exploré
    noeuds = 0                              # nombre de nœuds explorés

    while file:
        etat = file.popleft()               # on prend le plus ancien de la file
        noeuds += 1

        if est_but(etat):                   # même test d'objectif que pour A*
            chemin, actions = reconstruire_chemin(parents, etat)
            return {"chemin": chemin, "actions": actions,
                    "noeuds": noeuds, "limite_atteinte": False}

        if noeuds >= limite:
            return {"chemin": None, "actions": [], "noeuds": noeuds, "limite_atteinte": True}

        for action, suivant in voisins(etat):
            if suivant not in parents:      # on ne revisite jamais un état déjà vu
                parents[suivant] = (action, etat)
                file.append(suivant)        # il sera exploré après tous les états plus proches

    return {"chemin": None, "actions": [], "noeuds": noeuds, "limite_atteinte": False}
