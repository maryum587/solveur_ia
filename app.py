"""
app.py  —  POINT D'ENTRÉE DU PROJET
Lancement :   python app.py
Puis le navigateur s'ouvre sur http://localhost:8000

Serveur minimaliste basé uniquement sur la bibliothèque standard (http.server) :
    • GET  -> renvoie les fichiers du dossier interface/ (HTML, CSS, JS, polices)
    • POST -> appelle une fonction de api.py et renvoie du JSON
"""

import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

from api import ROUTES

DOSSIER_INTERFACE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interface")
TYPES_MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
              ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2",
              ".svg": "image/svg+xml", ".ico": "image/x-icon"}


class Gestionnaire(BaseHTTPRequestHandler):

    def do_GET(self):
        """Envoie un fichier statique de l'interface."""
        chemin = self.path.split("?")[0]
        if chemin == "/":
            chemin = "/index.html"
        fichier = os.path.normpath(os.path.join(DOSSIER_INTERFACE, chemin.lstrip("/")))
        # Sécurité : on refuse de sortir du dossier interface/
        if not fichier.startswith(DOSSIER_INTERFACE) or not os.path.isfile(fichier):
            self.repondre(404, b"Not found", "text/plain")
            return
        with open(fichier, "rb") as f:
            contenu = f.read()
        extension = os.path.splitext(fichier)[1]
        self.repondre(200, contenu, TYPES_MIME.get(extension, "application/octet-stream"))

    def do_POST(self):
        """Appelle la fonction de l'API correspondant à l'adresse demandée."""
        fonction = ROUTES.get(self.path)
        if fonction is None:
            self.repondre(404, b'{"erreur": "unknown route"}', "application/json")
            return
        try:
            taille = int(self.headers.get("Content-Length", 0))
            donnees = json.loads(self.rfile.read(taille) or b"{}")   # JSON reçu -> dictionnaire
            reponse = fonction(donnees)                              # calcul
            self.repondre(200, json.dumps(reponse).encode("utf-8"), "application/json")
        except Exception as erreur:                                  # on renvoie l'erreur à l'interface
            message = json.dumps({"ok": False, "message": "Server error: %s" % erreur})
            self.repondre(400, message.encode("utf-8"), "application/json")

    def repondre(self, code, contenu, type_mime):
        self.send_response(code)
        self.send_header("Content-Type", type_mime)
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenu)

    def log_message(self, *args):
        pass                                                         # console silencieuse


def main():
    port = 8000
    while True:                                                      # si le port est pris, on essaie le suivant
        try:
            # HTTPServer (et non ThreadingHTTPServer) : une requête à la fois,
            # ce qui évite que deux mesures de mémoire se perturbent mutuellement.
            serveur = HTTPServer(("127.0.0.1", port), Gestionnaire)
            break
        except OSError:
            port += 1
    adresse = "http://localhost:%d" % port
    print("Mochi's puzzle solver is running at", adresse)
    print("Press Ctrl+C to stop.")
    threading.Timer(0.8, lambda: webbrowser.open(adresse)).start()   # ouvre le navigateur
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nBye!")


if __name__ == "__main__":
    main()
