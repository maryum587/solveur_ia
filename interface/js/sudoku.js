// sudoku.js : onglet "Sudoku"

const Sudoku = (function () {
  const cases = [];          // 81 champs de saisie (ligne par ligne)
  let solution = null;       // réponse du serveur
  let base = null;           // grille au moment du "Solve" (pour rejouer les étapes)

  // ----- Construction de la grille 9x9 -----
  function construire() {
    const zone = $("#su-grille");
    for (let i = 0; i < 81; i++) {
      const champ = document.createElement("input");
      champ.type = "text";
      champ.inputMode = "numeric";
      champ.maxLength = 1;
      champ.setAttribute("aria-label", "Row " + (Math.floor(i / 9) + 1) + ", column " + (i % 9 + 1));
      if (i % 9 === 2 || i % 9 === 5) champ.classList.add("bloc-droit");
      if (Math.floor(i / 9) === 2 || Math.floor(i / 9) === 5) champ.classList.add("bloc-bas");
      champ.onfocus = quitterSolution;                       // modifier la grille efface la solution
      champ.oninput = function () {
        champ.value = champ.value.replace(/[^1-9]/g, "");    // seulement les chiffres 1 à 9
        champ.classList.remove("ia");
        champ.classList.toggle("donnee", champ.value !== "");
      };
      zone.appendChild(champ);
      cases.push(champ);
    }
  }

  function lireGrille() {                                    // champs -> liste de 9 listes de 9 entiers
    const grille = [];
    for (let r = 0; r < 9; r++) {
      const ligne = [];
      for (let c = 0; c < 9; c++) ligne.push(Number(cases[r * 9 + c].value) || 0);
      grille.push(ligne);
    }
    return grille;
  }

  function ecrireGrille(grille) {                            // liste de listes -> champs
    for (let i = 0; i < 81; i++) {
      const v = grille[Math.floor(i / 9)][i % 9];
      cases[i].value = v === 0 ? "" : v;
      cases[i].className = cases[i].className.replace(/\b(donnee|ia|dernier)\b/g, "").trim();
      if (v !== 0) cases[i].classList.add("donnee");
    }
  }

  function quitterSolution() {                               // retour au mode édition
    if (!solution) return;
    solution = null;
    lecteur.vider();
    ecrireGrille(base);
    $("#su-grille").classList.remove("resolu");
    $("#su-badge-statut").textContent = "Ready";
    metriquesVides($("#su-metriques"));
  }

  async function chargerExemple() {
    const r = await api("/api/sudoku/exemple", { niveau: $("#su-exemple").value });
    quitterSolution();
    ecrireGrille(r.grille);
    metriquesVides($("#su-metriques"));
    dire("Grid loaded. Press Solve when you are ready.", "calme");
  }

  function vider() {
    quitterSolution();
    ecrireGrille(Array.from({ length: 9 }, function () { return new Array(9).fill(0); }));
    dire("Empty grid. Type a few digits, or load an example.", "calme");
  }

  async function resoudre() {
    quitterSolution();
    base = lireGrille();
    $("#su-resoudre").disabled = true;
    dire("Let me think...", "pense");
    $("#su-badge-statut").textContent = "Thinking...";
    await new Promise(function (ok) { setTimeout(ok, 60); });
    const r = await api("/api/sudoku/resoudre", { grille: base, mrv: $("#su-mrv").checked });
    $("#su-resoudre").disabled = false;
    if (!r.ok) { dire(r.message, "oups"); $("#su-badge-statut").textContent = "Error"; return; }

    afficherMetriques($("#su-metriques"), r, "Cells filled", "Digits tried (nodes)",
                      [r.retours.toLocaleString("en-US"), "Backtracks"]);
    if (!r.resolu) {
      $("#su-badge-statut").textContent = r.limite_atteinte ? "Search stopped" : "No solution";
      dire(r.limite_atteinte ? "I stopped after too many tries. Try MRV." : "This grid has no solution.", "oups");
      return;
    }
    solution = r;
    $("#su-badge-statut").textContent = "Solution found";
    lecteur.charger(r.placements.length + 1);                // étape 0 = grille de départ
    dire("Solved with " + r.noeuds.toLocaleString("en-US") + " tries. " + phraseEffort(r.noeuds), "calme");
  }

  // Étape i = la grille de départ + les i premiers placements de la solution
  function surEtape(i) {
    if (!solution) return;
    ecrireGrille(base);
    for (let k = 0; k < i; k++) {
      const p = solution.placements[k];                      // [ligne, colonne, valeur]
      const champ = cases[p[0] * 9 + p[1]];
      champ.value = p[2];
      champ.classList.remove("donnee");
      champ.classList.add("ia");
      if (k === i - 1) champ.classList.add("dernier");       // la dernière case posée "pop"
    }
    const fini = i === solution.placements.length;
    $("#su-grille").classList.toggle("resolu", fini);
    if (fini) dire("Sudoku solved!", "heureux");
  }

  const lecteur = creerLecteur($("#su-controles"), surEtape);
  $("#su-mrv").onchange = function () {
    $("#su-badge-action").textContent = this.checked ? "Backtracking + MRV" : "Plain backtracking";
  };
  $("#su-charger").onclick = chargerExemple;
  $("#su-vider").onclick = vider;
  $("#su-resoudre").onclick = resoudre;

  construire();
  metriquesVides($("#su-metriques"));
  chargerExemple();

  // Pour l'onglet Comparaison : si une solution est affichée, on renvoie la grille de départ
  return { grille: function () { return solution ? base : lireGrille(); } };
})();
