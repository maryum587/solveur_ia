"""
metriques.py
------------
Mesure les performances d'une résolution :
    • temps d'exécution (ms)
    • pic de mémoire (Ko)
    • énergie estimée (mJ)  -> pour l'analyse "Green AI"
"""

import time          # chronomètre précis
import tracemalloc   # outil standard de Python qui mesure la mémoire utilisée

# HYPOTHÈSE (modèle simplifié) : un processeur de portable consomme environ 15 W
# quand il calcule. On ne mesure pas la vraie énergie, on l'ESTIME.
PUISSANCE_CPU_WATTS = 15.0


def energie_estimee_mj(duree_ms):
    """Énergie = puissance x temps.
    Astuce d'unités : 1 W x 1 ms = 1 mJ, donc mJ = Watts x millisecondes."""
    return duree_ms * PUISSANCE_CPU_WATTS


def mesurer(fonction):
    """Exécute `fonction` (sans argument) et mesure ses performances.

    On l'exécute DEUX fois :
      1ère fois : sans tracemalloc, pour avoir un temps non faussé
                  (tracemalloc ralentit le programme).
      2ème fois : avec tracemalloc, pour relever le pic de mémoire.
    Retourne (resultat, dictionnaire_de_metriques).
    """
    # ---- 1) Mesure du temps ----
    debut = time.perf_counter()                       # heure de départ
    resultat = fonction()                             # on lance la résolution
    duree_ms = (time.perf_counter() - debut) * 1000   # secondes -> millisecondes

    # ---- 2) Mesure de la mémoire ----
    tracemalloc.start()                               # on démarre l'espion mémoire
    fonction()                                        # on relance la même résolution
    _, pic_octets = tracemalloc.get_traced_memory()   # (mémoire actuelle, pic) en octets
    tracemalloc.stop()                                # on arrête l'espion

    metriques = {
        "temps_ms": round(duree_ms, 2),
        "memoire_ko": round(pic_octets / 1024, 1),    # octets -> kilo-octets
        "energie_mj": round(energie_estimee_mj(duree_ms), 2),
    }
    return resultat, metriques
