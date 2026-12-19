// labyrinthe.js : onglet "Dynamic maze"

const Labyrinthe = (function () {
  let laby = null;            // données du labyrinthe (grille, départ, arrivée, obstacles)
  let solution = null;        // réponse du serveur
  let agent = null;           // élément HTML de Mochi
  let spritesObstacles = [];  // éléments HTML des obstacles
  let lignes = 0, colonnes = 0;

  // Crée un sprite (élément positionné par transform) de la taille d'une case
  function creerSprite(classe, parent) {
    const el = document.createElement("div");
    el.className = classe;
    el.style.width = (100 / colonnes) + "%";
    el.style.height = (100 / lignes) + "%";
    el.innerHTML = "<div></div>";
    parent.appendChild(el);
    return el;
  }

  function placer(el, ligne, col) {
    el.style.transform = "translate(" + (col * 100) + "%, " + (ligne * 100) + "%)";
  }

  // ----- Dessin du labyrinthe -----
  function dessiner() {
    const zone = $("#la-grille");
    lignes = laby.grille.length;
    colonnes = laby.grille[0].length;
    zone.innerHTML = "";
    zone.classList.remove("resolu");
    zone.style.aspectRatio = colonnes + " / " + lignes;
    zone.style.gridTemplateColumns = "repeat(" + colonnes + ", 1fr)";
    zone.style.gridTemplateRows = "repeat(" + lignes + ", 1fr)";

    // Cases qui font partie du trajet d'un obstacle (voies de patrouille en pointillés)
    const patrouille = new Set();
    laby.obstacles.forEach(function (o) { o.trajet.forEach(function (p) { patrouille.add(p[0] + "," + p[1]); }); });

    for (let r = 0; r < lignes; r++) {
      for (let c = 0; c < colonnes; c++) {
        const cellule = document.createElement("div");
        cellule.className = "cellule";
        if (laby.grille[r][c] === "#") cellule.classList.add("mur");
        else if (patrouille.has(r + "," + c)) cellule.classList.add("patrouille");
        zone.appendChild(cellule);
      }
    }
    const arrivee = creerSprite("sprite arrivee", zone);
    placer(arrivee, laby.arrivee[0], laby.arrivee[1]);
    spritesObstacles = laby.obstacles.map(function (o) {
      const s = creerSprite("sprite obstacle", zone);
      placer(s, o.trajet[0][0], o.trajet[0][1]);              // position à t = 0
      return s;
    });
    agent = creerSprite("sprite agent", zone);
    placer(agent, laby.depart[0], laby.depart[1]);
    $("#la-badge-temps").textContent = "Time t = 0";
    $("#la-fgh").innerHTML = "&nbsp;";
  }

  async function nouveau() {
    const r = await api("/api/labyrinthe/nouveau", { graine: Math.floor(Math.random() * 100000) });
    reinitialiser(r.labyrinthe, "Fresh maze! Watch the obstacles on the dotted lanes.");
  }

  function reinitialiser(donnees, message) {
    laby = donnees;
    solution = null;
    lecteur.vider();
    dessiner();
    metriquesVides($("#la-metriques"));
    $("#la-badge-action").textContent = "Ready";
    if (message) dire(message, "calme");
  }

  async function resoudre() {
    $("#la-resoudre").disabled = true;
    $("#la-badge-action").textContent = "Thinking...";
    dire("Let me think...", "pense");
    await new Promise(function (ok) { setTimeout(ok, 60); });
    const r = await api("/api/labyrinthe/resoudre", { labyrinthe: laby, algo: $("#la-algo").value });
    $("#la-resoudre").disabled = false;
    afficherMetriques($("#la-metriques"), r, "Solution length (moves)", "Nodes explored");
    if (!r.resolu) {
      solution = null; lecteur.vider();
      $("#la-badge-action").textContent = "No path";
      dire(r.limite_atteinte ? "I stopped searching: too many nodes." : "No safe path exists in time.", "oups");
      return;
    }
    solution = r;
    $("#la-badge-action").textContent = "Path found";
    lecteur.charger(r.agent.length);
    dire("Found a safe path in " + r.longueur + " steps. " + phraseEffort(r.noeuds), "calme");
  }

  // Étape i : l'agent et les obstacles sont à leur position de l'instant t = i
  function surEtape(i) {
    if (!solution) return;
    const zone = $("#la-grille");
    placer(agent, solution.agent[i][0], solution.agent[i][1]);
    solution.obstacles_par_pas[i].forEach(function (p, k) { placer(spritesObstacles[k], p[0], p[1]); });
    $("#la-badge-temps").textContent = "Time t = " + i;

    // Traînée : un petit point sur chaque case déjà parcourue
    zone.querySelectorAll(".trace").forEach(function (t) { t.remove(); });
    for (let k = 0; k < i; k++) {
      const t = creerSprite("trace", zone);
      placer(t, solution.agent[k][0], solution.agent[k][1]);
    }

    const d = solution.details[i];
    const info = (d.h === null) ? "g = " + d.g + "  (BFS has no heuristic)"
                                : "g = " + d.g + "   h = " + d.h + "   f = g + h = " + d.f;
    $("#la-fgh").textContent = (i === 0 ? "Start" : solution.actions[i - 1]) + "  |  " + info;

    const fini = i === solution.agent.length - 1;
    zone.classList.toggle("resolu", fini);
    if (fini) dire("Goal reached safely!", "heureux");
  }

  const lecteur = creerLecteur($("#la-controles"), surEtape);
  $("#la-nouveau").onclick = nouveau;
  $("#la-resoudre").onclick = resoudre;

  api("/api/labyrinthe/nouveau", { graine: 1 }).then(function (r) { reinitialiser(r.labyrinthe); });
  metriquesVides($("#la-metriques"));

  return { donnees: function () { return laby; } };
})();
