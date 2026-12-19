// comparaison.js : onglet "Compare and theory"

(function () {
  function nombre(x) { return x.toLocaleString("en-US"); }

  // Une rangée de barres horizontales (largeur proportionnelle à la plus grande valeur)
  function barres(titre, lignes, cle, unite, classe) {
    const max = Math.max.apply(null, lignes.map(function (l) { return l[cle]; })) || 1;
    return '<div><h3>' + titre + '</h3>' + lignes.map(function (l) {
      const largeur = Math.max((l[cle] / max) * 100, 1.5);
      return '<div class="barre-ligne"><span>' + l.nom + '</span>' +
             '<div class="barre-fond"><div class="barre ' + classe + '" data-largeur="' + largeur + '"></div></div>' +
             '<span>' + nombre(l[cle]) + ' ' + unite + '</span></div>';
    }).join("") + '</div>';
  }

  function afficherResultat(r) {
    const zone = $("#cp-resultat");
    if (!r.ok) { zone.innerHTML = '<p class="aide">' + r.message + '</p>'; dire(r.message, "oups"); return; }

    // Meilleur = moins de nœuds explorés (parmi ceux qui ont trouvé une solution)
    const resolus = r.lignes.filter(function (l) { return l.resolu; });
    const meilleur = resolus.length ? Math.min.apply(null, resolus.map(function (l) { return l.noeuds; })) : null;

    let html = '<div class="defile-x"><table class="tableau"><thead><tr>' +
      '<th>Algorithm</th><th>Solution (' + r.unite + ')</th><th>Nodes explored</th><th>Time (ms)</th>' +
      '<th>Peak memory (KB)</th><th>Energy (mJ)</th><th>Status</th></tr></thead><tbody>';
    r.lignes.forEach(function (l) {
      const statut = l.resolu ? "Solved" : (l.limite ? "Stopped at node limit" : "No solution");
      html += '<tr class="' + (l.resolu && l.noeuds === meilleur ? "meilleur" : "") + '"><td>' + l.nom + '</td>' +
        '<td class="chiffre">' + (l.resolu ? l.longueur : "none") + '</td>' +
        '<td class="chiffre">' + nombre(l.noeuds) + '</td>' +
        '<td class="chiffre">' + l.temps_ms + '</td>' +
        '<td class="chiffre">' + nombre(l.memoire_ko) + '</td>' +
        '<td class="chiffre">' + l.energie_mj + '</td><td>' + statut + '</td></tr>';
    });
    html += '</tbody></table></div>' +
      '<p class="aide">The shaded row explored the fewest nodes. Energy is estimated as about 15 W x execution time.</p>' +
      '<div class="graphiques">' +
      barres("Nodes explored", r.lignes, "noeuds", "nodes", "") +
      barres("Estimated energy", r.lignes, "energie_mj", "mJ", "sauge") + '</div>';
    zone.innerHTML = html;

    // Les barres grandissent en douceur (on fixe la largeur après l'insertion dans la page)
    requestAnimationFrame(function () {
      zone.querySelectorAll(".barre").forEach(function (b) { b.style.width = b.dataset.largeur + "%"; });
    });

    // Phrase de Mochi : A* contre BFS, quand c'est pertinent
    if (resolus.length === r.lignes.length) {
      const maxN = Math.max.apply(null, r.lignes.map(function (l) { return l.noeuds; }));
      dire("The best one explored " + nombre(meilleur) + " nodes, the worst " + nombre(maxN) + ".", "heureux");
    } else {
      dire("One algorithm gave up at the node limit. That is the combinatorial explosion.", "calme");
    }
  }

  async function lancer() {
    const jeu = $("#cp-jeu").value;
    let corps = { jeu: jeu };
    if (jeu === "taquin") {
      const t = Taquin.etat();
      corps.taille = t.taille; corps.etat = t.etat;
    } else if (jeu === "labyrinthe") {
      corps.labyrinthe = Labyrinthe.donnees();
    } else {
      corps.grille = Sudoku.grille();
    }
    $("#cp-lancer").disabled = true;
    $("#cp-resultat").innerHTML = '<p class="aide">Running the algorithms on the same puzzle. Hard boards can take a few seconds...</p>';
    dire("Racing the algorithms...", "pense");
    await new Promise(function (ok) { setTimeout(ok, 60); });
    const r = await api("/api/comparer", corps);
    $("#cp-lancer").disabled = false;
    afficherResultat(r);
  }

  $("#cp-lancer").onclick = lancer;
})();
