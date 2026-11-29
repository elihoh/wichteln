# Einmalig lokal ausführen, um die Wichtel-Zuteilung zu würfeln:
#   python3 generate.py
#
# Benötigt das Paket "cryptography":
#   python3 -m pip install --user --only-binary=:all: cryptography
#
# Erzeugt:
#   - data.json  -> verschlüsselte Einträge, wird committed (enthält keinen einzigen Namen im Klartext)
#   - links.txt  -> fertige, persönliche Links pro Person, NICHT committen, einzeln verteilen
#
# names.json bleibt nur lokal (steht in .gitignore). Die Klartext-Zuordnung (wer beschenkt wen)
# wird nirgends gespeichert oder ausgegeben.

import base64
import hashlib
import json
import math
import secrets
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError:
    sys.exit(
        'Das Paket "cryptography" fehlt. Installieren mit:\n'
        "  python3 -m pip install --user --only-binary=:all: cryptography"
    )

# Basis-URL der späteren GitHub-Pages-Seite. Vor dem Verteilen der Links anpassen!
BASE_URL = "https://elihoh.github.io/wichteln/"

HERE = Path(__file__).resolve().parent


def derangement(names):
    """Zufällige Zuteilung, bei der niemand sich selbst zieht."""
    if len(names) < 2:
        raise SystemExit("Es werden mindestens 2 Namen benötigt.")
    rng = secrets.SystemRandom()
    while True:
        attempt = names[:]
        rng.shuffle(attempt)
        if all(a != b for a, b in zip(attempt, names)):
            return attempt


def pad_to(data, length):
    # Alle Einträge werden vor dem Verschlüsseln mit Null-Bytes auf dieselbe Länge aufgefüllt,
    # damit die Länge des Geheimtexts keine Rückschlüsse auf die Namen zulässt.
    return data.ljust(length, b"\0")


def encrypt(plaintext, token, pad_length):
    """plaintext: bytes"""
    # Schlüssel = SHA-256 des Tokens; muss zu deriveKey() in app.js passen.
    key = hashlib.sha256(token.encode("utf-8")).digest()
    iv = secrets.token_bytes(12)
    # AESGCM liefert Geheimtext + 16-Byte-Tag, genau das Format, das WebCrypto erwartet.
    ciphertext = AESGCM(key).encrypt(iv, pad_to(plaintext, pad_length), None)
    return {
        "iv": base64.b64encode(iv).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
    }


def main():
    names = json.loads((HERE / "names.json").read_text(encoding="utf-8"))

    if len(set(names)) != len(names):
        raise SystemExit("names.json enthält doppelte Namen.")

    recipients = derangement(names)

    # Eigener Name und gezogener Name werden gemeinsam verschlüsselt,
    # damit data.json keinen Namen im Klartext enthält.
    payloads = [
        json.dumps({"owner": o, "recipient": r}, ensure_ascii=False).encode("utf-8")
        for o, r in zip(names, recipients)
    ]

    # Einheitliche Länge: längster Eintrag (in Bytes), aufgerundet auf ein Vielfaches von 64
    pad_length = math.ceil(max(len(p) for p in payloads) / 64) * 64

    entries = []
    links = []
    for i, (owner, payload) in enumerate(zip(names, payloads)):
        token = secrets.token_urlsafe(16)
        entries.append({"id": i, **encrypt(payload, token, pad_length)})
        links.append(f"{owner}: {BASE_URL}#id={i}&key={token}")

    (HERE / "data.json").write_text(
        json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (HERE / "links.txt").write_text("\n".join(links) + "\n", encoding="utf-8")

    print(f"Fertig! {len(names)} Links wurden in links.txt geschrieben.")
    print("data.json wurde aktualisiert (kann committed werden, enthält keine Namen im Klartext).")
    print("links.txt NICHT committen – einzeln an die jeweilige Person verschicken.")


if __name__ == "__main__":
    main()
