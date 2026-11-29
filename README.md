# Wichteln 🎄

Verlost die Wichtel-Zuteilung für eure Gruppe und verteilt sie über persönliche Links –
ohne dass jemand außer dem Empfänger sein eigenes Los sehen kann, obwohl die Seite über
GitHub Pages öffentlich gehostet wird.

## Wie es funktioniert

1. Die Zuteilung wird **einmalig lokal** mit `generate.py` gewürfelt (jeder bekommt
   jemand anderen, niemand sich selbst).
2. Jede Person bekommt dabei einen eigenen, zufälligen Schlüssel. Ihr eigener Name und
   der gezogene Name werden damit gemeinsam verschlüsselt und landen so in `data.json`.
3. `data.json` kann bedenkenlos öffentlich auf GitHub liegen – sie enthält keinen
   einzigen Namen im Klartext. Ohne den passenden Schlüssel (der nur im jeweiligen
   persönlichen Link steht) lässt sich daraus weder lesen, wer mitmacht, noch wer wen
   beschenkt. Öffentlich erkennbar ist nur die Anzahl der Einträge.
4. `names.json` bleibt nur auf dem eigenen Rechner (steht in `.gitignore`).
5. Jede Person öffnet ihren eigenen Link, klickt auf "Mein Los aufdecken" und wird erst
   dann mit Namen begrüßt und sieht ihr eigenes Ergebnis.

## Schritt für Schritt

### 1. Namen eintragen

In [`names.json`](names.json) die echten Namen eintragen. Die Datei wird **nicht**
committed (siehe `.gitignore`), die Namen landen also nicht auf GitHub.

### 2. Zuteilung würfeln

Benötigt wird Python 3 mit dem Paket `cryptography`. Einmalig installieren:

```bash
python3 -m pip install --user --only-binary=:all: cryptography
```

(`--only-binary` lädt ein fertiges Paket herunter, statt es selbst zu kompilieren – so
klappt es auch ohne aktuelle Apple Command Line Tools.)

Dann im Projektordner:

```bash
python3 generate.py
```

Das erzeugt/aktualisiert:
- `data.json` – verschlüsselte Einträge ohne Namen im Klartext (wird committed)
- `links.txt` – die fertigen persönlichen Links pro Person (**wird nicht committed**,
  siehe `.gitignore`)

### 3. Basis-URL anpassen

In `generate.py` ganz oben `BASE_URL` auf die echte GitHub-Pages-URL setzen, z. B.:

```python
BASE_URL = "https://dein-user.github.io/wichteln/"
```

Danach `python3 generate.py` erneut ausführen, damit die Links in `links.txt` stimmen.

### 4. Lokal ausprobieren (optional)

`index.html` lässt sich nicht per Doppelklick testen, weil der Browser `data.json` dann
nicht laden darf. Stattdessen im Projektordner einen kleinen Server starten:

```bash
python3 -m http.server
```

Dann einen Link aus `links.txt` öffnen und den Teil vor dem `#` durch
`http://localhost:8000/` ersetzen.

### 5. Auf GitHub veröffentlichen

```bash
git init
git add .
git commit -m "Wichteln-App"
git branch -M main
git remote add origin <URL deines leeren GitHub-Repos>
git push -u origin main
```

Dann in den Repo-Einstellungen unter **Settings → Pages** als Quelle den `main`-Branch
(Root) aktivieren. Nach ein bis zwei Minuten ist die Seite unter der GitHub-Pages-URL
erreichbar.

### 6. Links verteilen

Aus `links.txt` jeder Person ihren eigenen Link einzeln schicken (WhatsApp, Mail, …).
Diese Datei bitte **nicht** in der Gruppe posten – sie verrät zwar nicht, wer wen
beschenkt, aber jeder Link gehört exklusiv einer Person.

## Hinweis zur Sicherheit

Das Verfahren schützt zuverlässig gegen "neugierige Mitwichtler", die den Quellcode
oder `data.json` auf GitHub durchsuchen – ohne den zufälligen Schlüssel aus dem
persönlichen Link lässt sich weder ein Name noch eine Zuteilung entschlüsseln. Es ist kein Schutz gegen
jemanden, der den fertigen Link einer anderen Person abfängt oder einsieht.

## Nächstes Jahr wiederverwenden

Einfach `names.json` aktualisieren und `python3 generate.py` erneut ausführen – das
überschreibt `data.json` und `links.txt` mit einer neuen Zuteilung.
