// taquin.js : onglet "Sliding puzzle"

const Taquin = (function () {
  let taille = 3;            // 3 = 8-Puzzle, 4 = 15-Puzzle
  let plateau = but();       // configuration de départ affichée (liste de nombres, 0 = vide)
  let solution = null;       // réponse du serveur après "Solve"
  const elements = {};       // tuiles HTML, indexées par leur numéro

  function but() {           // 1, 2, ..., n*n-1, 0
    const n = taille, etat = [];
    for (let i = 1; i < n * n; i++) etat.push(i);
    etat.push(0);
    return etat;
  }

  // ----- Affichage -----
  function construirePlateau() {
    const zone = $("#tq-plateau");
    zone.innerHTML = "";
    zone.classList.remove("resolu");
    for (let t = 1; t < taille * taille; t++) {
      const tuile = document.createElement("div");
      tuile.className = "tuile";
      tuile.style.width = (100 / taille) + "%";
      tuile.style.height = (100 / taille) + "%";
      tuile.innerHTML = '<div class="tuile-corps">' + t + "</div>";
      tuile.onclick = function () { clicTuile(t); };
      zone.appendChild(tuile);
      elements[t] = tuile;
    }
  }

  // Place chaque tuile à sa position (le CSS anime le déplacement)
  function afficher(etat) {
    etat.forEach(function (tuile, index) {
      if (tuile === 0) return;
      const ligne = Math.floor(index / taille), col = index % taille;
      elements[tuile].style.transform = "translate(" + (col * 100) + "%, " + (ligne * 100) + "%)";
    });
  }

  // ----- Vérification (inversions + résolubilité), faite par Python -----
  async function verifier() {
    const badge = $("#tq-badge-resoluble");
    const r = await api("/api/taquin/verifier", { taille: taille, etat: plateau });
    if (!r.valide) {
      badge.textContent = "Invalid board";
      badge.className = "badge pixel rose";
    } else if (r.resoluble) {
      badge.textContent = "Inversions: " + r.inversions + " | Solvable";
      badge.className = "badge pixel";
    } else {
      badge.textContent = "Inversions: " + r.inversions + " | Unsolvable";
      badge.className = "badge pixel rose";
    }
    return r;
  }

  // Quand la grille change, l'ancienne solution n'a plus de sens
  function nouveauPlateau(etat, message) {
    plateau = etat;
    solution = null;
    lecteur.vider();
    afficher(plateau);
    $("#tq-plateau").classList.remove("resolu");
    $("#tq-fgh").innerHTML = "&nbsp;";
    $("#tq-badge-action").textContent = "Ready";
    metriquesVides($("#tq-metriques"));
    verifier().then(function (r) {
      if (!r.valide) dire(r.message, "oups");
      else if (!r.resoluble) dire("This board can never be solved: the inversion count breaks the parity rule.", "oups");
      else if (message) dire(message, "calme");
    });
  }

  // ----- Actions de l'utilisateur -----
  function clicTuile(t) {                       // déplacement manuel d'une tuile
    if (solution) { dire("Shuffle or reset the board to move tiles yourself.", "calme"); return; }
    const i = plateau.indexOf(t), v = plateau.indexOf(0);
    const l1 = Math.floor(i / taille), c1 = i % taille, l2 = Math.floor(v / taille), c2 = v % taille;
    if (Math.abs(l1 - l2) + Math.abs(c1 - c2) !== 1) return;     // pas voisine de la case vide
    const copie = plateau.slice();
    copie[v] = t; copie[i] = 0;
    nouveauPlateau(copie, "Nice move.");
  }

  async function melanger(message) {
    const r = await api("/api/taquin/nouveau", { taille: taille, difficulte: $("#tq-difficulte").value });
    nouveauPlateau(r.etat, typeof message === "string" ? message : "Shuffled! It is always solvable.");
  }

  function appliquerPerso() {
    const nombres = $("#tq-perso").value.trim().split(/[\s,;]+/).map(Number);
    if (nombres.some(isNaN) || nombres.length !== taille * taille) {
      dire("I need exactly " + (taille * taille) + " numbers, from 0 to " + (taille * taille - 1) + ".", "oups");
      return;
    }
    nouveauPlateau(nombres, "Custom board loaded. Let me check it.");
  }

  async function resoudre() {
    const verif = await verifier();
    if (!verif.valide || !verif.resoluble) { dire(verif.message, "oups"); return; }
    const algo = $("#tq-algo").value;
    $("#tq-resoudre").disabled = true;
    $("#tq-badge-action").textContent = "Thinking...";
    dire("Let me think...", "pense");
    await new Promise(function (ok) { setTimeout(ok, 60); });      // laisse le navigateur afficher le message
    const r = await api("/api/taquin/resoudre", { taille: taille, etat: plateau, algo: algo });
    $("#tq-resoudre").disabled = false;
    if (!r.ok) { dire(r.message, "oups"); $("#tq-badge-action").textContent = "Error"; return; }

    afficherMetriques($("#tq-metriques"), r, "Solution length (moves)", "Nodes explored");
    if (!r.resolu) {
      solution = null; lecteur.vider();
      $("#tq-badge-action").textContent = "Search stopped";
      dire("I stopped after " + r.noeuds.toLocaleString("en-US") + " nodes. This board is too big for this algorithm.", "oups");
      return;
    }
    solution = r;
    $("#tq-badge-action").textContent = "Solution found";
    lecteur.charger(r.etats.length);
    if (r.longueur === 0) dire("It is already solved!", "heureux");
    else dire("Found it in " + r.longueur + " moves. " + phraseEffort(r.noeuds), "calme");
  }

  // ----- Lecture de la solution -----
  function surEtape(i) {
    if (!solution) return;
    afficher(solution.etats[i]);
    const d = solution.details[i];
    const info = (d.h === null) ? "g = " + d.g + "  (BFS has no heuristic)"
                                : "g = " + d.g + "   h = " + d.h + "   f = g + h = " + d.f;
    const action = i === 0 ? "Start" : solution.actions[i - 1];
    $("#tq-fgh").textContent = action + "  |  " + info;
    const fini = (i === solution.etats.length - 1) && solution.longueur > 0;
    $("#tq-plateau").classList.toggle("resolu", fini);
    if (fini) dire("Solved in " + solution.longueur + " moves!", "heureux");
  }

  const lecteur = creerLecteur($("#tq-controles"), surEtape);

  // ----- Branchement des boutons -----
  document.querySelectorAll("[data-taille]").forEach(function (b) {
    b.onclick = function () {
      document.querySelectorAll("[data-taille]").forEach(function (x) { x.classList.remove("actif"); });
      b.classList.add("actif");
      taille = Number(b.dataset.taille);
      $("#tq-perso").placeholder = taille === 3 ? "Custom: 1 2 3 4 5 6 7 8 0" : "Custom: 1 2 ... 15 0";
      construirePlateau();
      melanger(taille === 3 ? "8-Puzzle shuffled and ready." : "15-Puzzle ready. A* copes well, BFS will struggle.");
    };
  });
  $("#tq-melanger").onclick = function () { melanger(); };
  $("#tq-reset").onclick = function () { nouveauPlateau(but(), "Back to the goal board."); };
  $("#tq-appliquer").onclick = appliquerPerso;
  $("#tq-resoudre").onclick = resoudre;

  // ----- Démarrage -----
  construirePlateau();
  metriquesVides($("#tq-metriques"));
  afficher(plateau);
  melanger();

  return { etat: function () { return { taille: taille, etat: plateau }; } };
})();
