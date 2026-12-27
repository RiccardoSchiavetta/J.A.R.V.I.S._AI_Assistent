"""Italiano."""
from comandi import GIORNI as _G, durata_parlata, orario_parlato, giorni_parlati, e_risveglio
from comandi import interpreta as _interpreta
from lingue import richiesta_lingua

CODICE = "it"
NOME = "italiano"
STT = "it-IT"
STT_RIPOSO = ("it-IT", "en-US")      # da riposo anche in inglese: "wake up, daddy's home"
TTS_GTTS = {"lang": "it"}
VOCE_EDGE = None                     # italiano: voce gTTS

GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre"]

ALIAS_WAKE = ["jarvis", "giarvis", "iarvis", "service", "servis", "services", "travis", "davis", "mavis",
              "harvest", "svegliati", "computer", "assistente"]
ALIAS_SPEGNITI = ["spegniti", "spegneti", "spegni ti", "shutdown", "shut down", "esci", "chiudi tutto", "termina", "addio"]
PAROLE_VUOTE = {"ehi", "ehy", "hey", "ok", "senti", "ciao", "buongiorno", "buonasera"}


def interpreta(testo, app_note=()):
    lingua = richiesta_lingua(testo)
    if lingua:
        return {"tipo": "lingua", "codice": lingua}
    return _interpreta(testo, app_note=app_note)


T = {
    "default": "Sistemi Online. Sono a sua piena disposizione Signore.",
    "lingua": "Certo, Signore. Da ora parlo italiano.",
    "si": "Sì Signore?",
    "nessun_comando": "Non ho udito alcun comando, Signore.",
    "parli": "Parli pure, Signore.",
    "spegni": "Spengo i sistemi. È stato un piacere servirla, Signore.",
    "offline_testo": "Sistemi Offline.",
    "analisi": "Analisi: {q}...",
    "comando": "Comando: {q}",
    "limite": "Ho raggiunto il limite di richieste, Signore. Riprovi tra un minuto.",
    "chiave": "La mia chiave di accesso non risulta valida, Signore.",
    "modello": "Il modello configurato non è più disponibile, Signore.",
    "server": "I server neurali richiedono manutenzione, Signore.",
    "vuota": "Non sono riuscito a formulare una risposta, Signore.",
    "offline": "Sono Offline.",
    "errore_comando": "Non sono riuscito a eseguire il comando, Signore.",
    "evento_tra": "Signore, tra {minuti} minuti ha: {titolo}.",
    "evento_ora": "Signore, è l'ora di: {titolo}.",
    "nessun_timer": "Non ci sono timer attivi, Signore.",
    "nessun_timer_canc": "Non ci sono timer da cancellare, Signore.",
    "timer_cancellato": "Timer cancellato.",
    "timer_cancellati": "Timer cancellati.",
    "timer_non_trovo": "Non trovo un timer {nome}, Signore.",
    "timer_quale": "Ho più timer attivi, Signore: dica quale, oppure cancelli tutti i timer.",
    "nessuna_sveglia": "Non ci sono sveglie attive, Signore.",
    "nessuna_sveglia_canc": "Non ci sono sveglie da cancellare, Signore.",
    "sveglia_cancellata": "Sveglia cancellata.",
    "sveglie_cancellate": "Sveglie cancellate.",
    "sveglia_non_trovo": "Non trovo una sveglia a quell'ora, Signore.",
    "sveglia_quale": "Ho più sveglie attive, Signore: dica a che ora, oppure cancelli tutte le sveglie.",
    "riposo": "A più tardi, Signore. Entro in modalità riposo.",
    "gia_sveglio": "Sono già sveglio, Signore.",
    "rimando": "Rimando di {minuti} minuti.",
    "niente_suona": "Non c'è nessuna sveglia che suona, Signore.",
    "nessun_brano": "Non c'è un altro brano in lista, Signore.",
    "suona": "Sta suonando {titolo}, Signore.",
    "non_suona": "Non c'è nulla in riproduzione che io possa vedere, Signore.",
    "quale_radio": "Quale radio vuole ascoltare, Signore?",
    "radio_no": "Non riesco a trovare la radio {nome}, Signore.",
    "tua_musica": "la tua musica",
    "niente_musica": "Non ho musica sulla tablet né una radio preferita, Signore. Provi con: metti radio deejay.",
    "serve_ytdlp": "Per cercare musica su internet serve yt-dlp, Signore.",
    "musica_no": "Non riesco ad avviare la musica, Signore.",
}


def ora_parlata(h, m):
    if (h, m) == (0, 0):
        return "È mezzanotte, Signore."
    if h == 1:
        return "È l'una" + (f" e {m}" if m else "") + ", Signore."
    return f"Sono le {h}" + (f" e {m}" if m else "") + ", Signore."


def data_parlata(n):
    return f"Oggi è {GIORNI[n.weekday()]} {n.day} {MESI[n.month - 1]} {n.year}, Signore."


def data_ora(n):
    return f"{GIORNI[n.weekday()]} {n.day} {MESI[n.month - 1]} {n.year}, ore {n:%H:%M}"


def giorno_relativo(dt, oggi):
    delta = (dt.date() - oggi).days
    if delta <= 0:
        return "oggi"
    if delta == 1:
        return "domani"
    if delta == 2:
        return "dopodomani"
    if delta < 7:
        return GIORNI[dt.weekday()]
    return f"{dt.day} {MESI[dt.month - 1]}"


def alle(h, m):
    if (h, m) == (0, 0):
        return "a mezzanotte"
    return ("all'una" if h == 1 else f"alle {h}") + (f" e {m}" if m else "")


def timer_impostato(nome, sec):
    return f"Timer{' ' + nome if nome else ''} di {durata_parlata(sec)} impostato."


def timer_manca(voci):
    if len(voci) == 1:
        nome, sec = voci[0]
        return f"Al timer{' ' + nome if nome else ''} mancano {durata_parlata(sec)}."
    return "Timer attivi. " + ". ".join((f"{n}: " if n else "") + durata_parlata(s) for n, s in voci) + "."


def sveglia_ricorrente(ore, minuti, giorni):
    return f"Sveglia impostata per {orario_parlato(ore, minuti)}, {giorni_parlati(giorni)}."


def sveglia_impostata(ore, minuti, quando):
    return f"Sveglia impostata per {orario_parlato(ore, minuti)}, {quando}."


def sveglia_tra(sec):
    return f"Sveglia impostata tra {durata_parlata(sec)}."


def elenco_sveglie(parti):
    """parti: [(ore, minuti, quando)]"""
    frasi = [f"{orario_parlato(o, m)}, {q}" for o, m, q in parti]
    return ("Una sveglia: " if len(frasi) == 1 else f"{len(frasi)} sveglie: ") + ". ".join(frasi) + "."


def benvenuto(evento=None):
    """evento: (titolo, quando, ora, minuti) oppure None; ora None = tutto il giorno."""
    testo = "Bentornato a casa, Signore."
    if evento:
        titolo, quando, h, m = evento
        testo += f" Il prossimo impegno è {titolo}, {quando}" + ("." if h is None else f" {alle(h, m)}.")
    return testo


def testo_squillo(tipo, nome, ora):
    if tipo == "timer":
        return "TIMER " + (nome.upper() + " " if nome else "") + "SCADUTO"
    return f"SVEGLIA {ora}" + (" - " + nome.upper() if nome else "")


METEO = {
    0: "sereno", 1: "prevalentemente sereno", 2: "parzialmente nuvoloso", 3: "coperto",
    45: "nebbia", 48: "nebbia con brina", 51: "pioviggine leggera", 53: "pioviggine",
    55: "pioviggine intensa", 56: "pioviggine gelata", 57: "pioviggine gelata",
    61: "pioggia debole", 63: "pioggia", 65: "pioggia forte", 66: "pioggia gelata",
    67: "pioggia gelata forte", 71: "neve debole", 73: "neve", 75: "neve forte",
    77: "nevischio", 80: "rovesci deboli", 81: "rovesci", 82: "rovesci violenti",
    85: "rovesci di neve", 86: "forti rovesci di neve", 95: "temporale",
    96: "temporale con grandine", 99: "temporale con forte grandine",
}
METEO_ALTRO = "variabile"


def contesto_calendario(stato, voci, giorni, altri, vecchi):
    """stato: non_configurato / non_disponibile / ok; voci: [(quando, ora o None, titolo)]"""
    if stato == "non_configurato":
        return "[CALENDARIO: non configurato]"
    if stato == "non_disponibile":
        return "[CALENDARIO: non disponibile al momento]"
    righe = [f"{q} {o}: {t}" if o else f"{q} tutto il giorno: {t}" for q, o, t in voci]
    if altri:
        righe.append("altri eventi più avanti")
    nota = " (dati non aggiornati)" if vecchi else ""
    return f"[CALENDARIO prossimi eventi in ordine, fino a {giorni} giorni{nota}: " + ("; ".join(righe) or "nessun impegno") + "]"


def contesto_meteo(m, desc):
    parti = [f"{m['temp']} gradi", desc, f"minima {m['min']}", f"massima {m['max']}"]
    if m["pioggia"] is not None:
        parti.append(f"probabilità di pioggia fino al {m['pioggia']}% nelle prossime 6 ore")
    if m["vento"] is not None:
        parti.append(f"vento fino a {m['vento']} km/h")
    return "[METEO locale: " + ", ".join(parti) + "]"


DOMANDA = "Domanda"
SENZA_WEB = "[Ricerca web momentaneamente non disponibile: se serve un dato in tempo reale, dillo.]"
SYSTEM_PROMPT = None   # quello italiano resta in jarvis.py

# Testi dell'interfaccia
UI = {
    "locale": "it-IT",
    "stati": {},
    "eventi": "PROSSIMI EVENTI", "tocca": "TOCCA QUI PER PARLARE", "ferma": "FERMA", "rimanda": "RIMANDA",
    "musica": "MUSICA", "cerco": "CERCO", "pausa": "IN PAUSA", "riproduzione": "IN RIPRODUZIONE", "diretta": "IN DIRETTA",
    "non_config": "Calendario non configurato", "caricamento": "Caricamento...", "errore": "ERRORE",
    "non_agg": "NON AGGIORNATO DA {n} MIN", "agg": "AGG.", "vuoto": "Nessun impegno in programma",
    "oggi": "OGGI", "domani": "DOMANI", "giornata": "GIORNATA", "in_corso": "IN CORSO",
    "ora": "ora", "tra": "tra {t}", "g": "g",
    "meteo": "METEO", "meteo_no": "Meteo non disponibile", "min": "MIN", "max": "MAX",
    "pioggia": "PIOGGIA 6H", "vento": "VENTO", "vecchi": "DATI NON AGGIORNATI",
    "timer": "TIMER", "sveglia": "SVEGLIA", "offline": "Server non raggiungibile", "ascolto": "TI ASCOLTO...",
}
