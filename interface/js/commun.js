// commun.js : outils partagés par tous les onglets

// Raccourci pour trouver un élément de la page
function $(selecteur, racine) { return (racine || document).querySelector(selecteur); }

// Envoie une requête au serveur Python (api.py) et renvoie la réponse JSON
async function api(chemin, corps) {
  const reponse = await fetch(chemin, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corps || {}),
  });
  return reponse.json();
}

// ---------- Compagnon Mochi : humeur + bulle de texte ----------
// humeur : "calme", "pense", "heureux" ou "oups"
function dire(texte, humeur) {
  $("#compagnon").dataset.humeur = humeur || "calme";
  $("#bulle").textContent = texte;
}

// Phrase de Mochi selon l'effort de recherche (nombre de nœuds explorés)
function phraseEffort(noeuds) {
  if (noeuds < 300) return "That was a breeze.";
  if (noeuds < 5000) return "Took a little thinking.";
  if (noeuds < 50000) return "Quite a lot of searching!";
  return "Whew, that was a big search.";
}

// ---------- Lecteur pas-à-pas : Play, Pause, Previous, Next, Speed ----------
// `surEtape(i)` est appelée à chaque fois qu'on change d'étape.
const DELAIS_MS = [1400, 900, 550, 320, 150];   // vitesse 1 (lent) à 5 (rapide)

function creerLecteur(conteneur, surEtape) {
  conteneur.className = "controles";
  conteneur.innerHTML =
    '<button class="secondaire" data-act="debut">Restart</button>' +
    '<button class="secondaire" data-act="prec">Previous</button>' +
    '<button data-act="lire">Play</button>' +
    '<button class="secondaire" data-act="suiv">Next</button>' +
    '<span class="badge rose pixel compteur" data-act="compteur">Step 0 / 0</span>' +
    '<label class="vitesse">Speed <input type="range" min="1" max="5" value="3" data-act="vitesse"></label>';

  const bouton = (nom) => $('[data-act="' + nom + '"]', conteneur);
  let total = 0, courant = 0, minuteur = null;

  function majInterface() {
    $('[data-act="compteur"]', conteneur).textContent = "Step " + courant + " / " + Math.max(total - 1, 0);
    const actif = total > 1;
    bouton("debut").disabled = !actif || courant === 0;
    bouton("prec").disabled = !actif || courant === 0;
    bouton("suiv").disabled = !actif || courant >= total - 1;
    bouton("lire").disabled = !actif;
    bouton("lire").textContent = minuteur ? "Pause" : "Play";
  }

  function aller(i) {                       // affiche l'étape i
    courant = Math.min(Math.max(i, 0), total - 1);
    surEtape(courant);
    majInterface();
  }

  function pause() {
    if (minuteur) { clearInterval(minuteur); minuteur = null; }
    majInterface();
  }

  function lire() {
    pause();
    if (courant >= total - 1) aller(0);     // si on est à la fin, on recommence
    const delai = DELAIS_MS[bouton("vitesse").value - 1];
    minuteur = setInterval(function () {
      if (courant >= total - 1) { pause(); return; }
      aller(courant + 1);
      if (courant >= total - 1) pause();    // arrêt automatique à la fin
    }, delai);
    majInterface();
  }

  bouton("debut").onclick = function () { pause(); aller(0); };
  bouton("prec").onclick = function () { pause(); aller(courant - 1); };
  bouton("suiv").onclick = function () { pause(); aller(courant + 1); };
  bouton("lire").onclick = function () { minuteur ? pause() : lire(); };
  bouton("vitesse").oninput = function () { if (minuteur) lire(); };   // applique la nouvelle vitesse

  majInterface();
  return {
    charger: function (nbEtapes) { pause(); total = nbEtapes; aller(0); },
    vider: function () { pause(); total = 0; courant = 0; majInterface(); },
    pause: pause,
  };
}

// ---------- Affichage des métriques ----------
// `r` = réponse du serveur ; `libelleLongueur` et `libelleNoeuds` s'adaptent au jeu.
function afficherMetriques(conteneur, r, libelleLongueur, libelleNoeuds, extra) {
  const longueur = r.resolu ? r.longueur : "none";
  const cartes = [
    [longueur, libelleLongueur],
    [r.noeuds.toLocaleString("en-US"), libelleNoeuds],
    [r.temps_ms + " ms", "Execution time"],
    [r.memoire_ko.toLocaleString("en-US") + " KB", "Peak memory"],
    [r.energie_mj + " mJ", "Estimated energy"],
  ];
  if (extra) cartes.push(extra);
  conteneur.innerHTML = cartes.map(function (c) {
    return '<div class="metrique"><div class="valeur">' + c[0] + '</div><div class="nom">' + c[1] + '</div></div>';
  }).join("") +
    '<p class="note-metriques">Energy is an estimate: about 15 W x execution time.</p>';
}

function metriquesVides(conteneur) {
  conteneur.innerHTML = '<p class="vide">Press Solve to see the results here.</p>';
}

// ---------- Onglets ----------
document.querySelectorAll(".onglet").forEach(function (bouton) {
  bouton.onclick = function () {
    document.querySelectorAll(".onglet").forEach(function (b) { b.classList.remove("actif"); });
    document.querySelectorAll(".panneau").forEach(function (p) { p.classList.remove("actif"); });
    bouton.classList.add("actif");
    $("#onglet-" + bouton.dataset.onglet).classList.add("actif");
  };
});
