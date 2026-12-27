"""Le lingue di Jarvis: un file per lingua con frasi, voce, riconoscimento e comandi."""
import importlib
import re
import unicodedata

DISPONIBILI = ("it", "en")


def carica(codice):
    codice = str(codice or "it").strip().lower()[:2]
    return importlib.import_module(f"lingue.{codice if codice in DISPONIBILI else 'it'}")


def richiesta_lingua(testo):
    """"parla inglese" / "switch to Italian": restituisce "en", "it" o None. Vale in entrambe le lingue."""
    t = unicodedata.normalize("NFD", (testo or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    if len(t.split()) > 8:
        return None
    verbo = r"\b(?:parla|parlami|parliamo|passa|cambia|metti|imposta|speak|switch|change|talk|set)\b"
    for codice, nomi in (("en", r"inglese|english"), ("it", r"italiano|italian")):
        if re.search(verbo + r"(?: \S+){0,3}? (?:in |all'|al |to )?(?:" + nomi + r")\b", t) or \
           re.search(r"\ball'(?:" + nomi + r")\b", t):
            return codice
    return None
