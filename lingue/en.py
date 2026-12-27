"""English (British): Jarvis speaks and understands English."""
import re

from lingue import richiesta_lingua

CODICE = "en"
NOME = "English"
STT = "en-GB"
STT_RIPOSO = ("en-GB",)
TTS_GTTS = {"lang": "en", "tld": "co.uk"}     # ripiego: voce britannica di gTTS
VOCE_EDGE = "en-GB-RyanNeural"                # voce maschile britannica (serve edge-tts)

GIORNI = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MESI = ["January", "February", "March", "April", "May", "June", "July",
        "August", "September", "October", "November", "December"]
_G = [g.lower() for g in GIORNI]
_RE_G = "(?:" + "|".join(_G) + ")"

ALIAS_WAKE = ["jarvis", "jervis", "travis", "computer"]
ALIAS_SPEGNITI = ["shutdown", "shut down", "power down", "go offline"]
PAROLE_VUOTE = {"hey", "hi", "hello", "ok", "okay", "yo", "good", "morning", "evening"}
_WAKE = r"(?:(?:hey|ok|okay) )?(?:jarvis|jervis|travis|computer)\b"


# --- normalizzazione e numeri ------------------------------------------------
def normalizza(testo):
    t = (testo or "").lower().replace("\u2019", "'")
    t = re.sub(r"\b([ap])\.\s?m\.?", r"\1m", t)
    t = re.sub(r"[,;!?]|\.(?!\d)", " ", t)
    t = re.sub(r"(?<=[a-z])-(?=[a-z])", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def senza_wake(t):
    return re.sub(r"^" + _WAKE + r" ?", "", t).strip()


_UNITA = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen".split())}
_DECINE = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))


def cifre(t):
    """"twenty five minutes" -> "25 minutes"."""
    tok, out, i = t.split(" "), [], 0
    while i < len(tok):
        w, nxt = tok[i], tok[i + 1] if i + 1 < len(tok) else ""
        if w in _DECINE:
            n = _DECINE[w]
            if 0 < _UNITA.get(nxt, 0) < 10:
                n += _UNITA[nxt]
                i += 1
            out.append(str(n))
        elif w in _UNITA and not (w == "one" and nxt not in ("hour", "minute", "second", "o'clock", "am", "pm")
                                  and (i == 0 or tok[i - 1] not in ("at", "for", "to", "past", "volume"))):
            out.append(str(_UNITA[w]))
        else:
            out.append(w)
        i += 1
    return " ".join(out)


def estrai_durata(t):
    t = cifre(t)
    t = re.sub(r"\bhalf (?:an |a )?hour\b", "30 minutes", t)
    t = re.sub(r"\b3 quarters of an hour\b", "45 minutes", t)
    t = re.sub(r"\b(?:a )?quarter of an hour\b", "15 minutes", t)
    t = re.sub(r"\b(?:an|a|1) hour and a half\b", "90 minutes", t)
    t = re.sub(r"\b(\d+) hours? and a half\b|\b(\d+) and a half hours?\b",
               lambda m: f"{int(m.group(1) or m.group(2)) * 60 + 30} minutes", t)
    t = re.sub(r"\b(\d+) and a half minutes?\b|\b(\d+) minutes? and a half\b",
               lambda m: f"{int(m.group(1) or m.group(2)) * 60 + 30} seconds", t)
    t = re.sub(r"\b(?:an|a) (hour|minute)\b", r"1 \1", t)
    tot, trovato = 0.0, False
    for num, u in re.findall(r"(\d+(?:\.\d+)?) ?(hours?|hrs?|minutes?|mins?|seconds?|secs?)\b", t):
        trovato = True
        tot += float(num) * (3600 if u.startswith("h") else 60 if u.startswith("m") else 1)
    if trovato:
        return int(round(tot))
    m = re.search(r"\btimer (?:for )?(\d+)\b", t)
    return int(m.group(1)) * 60 if m else None


# --- orari e giorni ----------------------------------------------------------
def estrai_orario(t):
    t = cifre(t)
    t = re.sub(r"\b(?:noon|midday)\b", "12:00 pm", t)
    t = re.sub(r"\bmidnight\b", "0:00", t)
    am = re.search(r"\b\d{1,2}(?::\d{2}| \d{2})? ?am\b|\bin the morning\b|\bthis morning\b", t)
    pm = re.search(r"\b\d{1,2}(?::\d{2}| \d{2})? ?pm\b|\bin the (?:evening|afternoon)\b|\btonight\b|\bat night\b", t)
    m = re.search(r"\b(half|quarter|\d{1,2}(?: minutes?)?) (past|to) (\d{1,2})\b", t)
    if m:
        q, verso, ore = m.group(1), m.group(2), int(m.group(3))
        minuti = 30 if q == "half" else 15 if q == "quarter" else int(q.split()[0])
        if verso == "to":
            ore, minuti = ore - 1, 60 - minuti
    else:
        m = re.search(r"\b(?:at|for) (\d{1,2})(?:[: ](\d{2}))?(?!\d)(?! ?(?:minutes?|mins?|hours?|seconds?)\b)", t) \
            or re.search(r"\b(\d{1,2}):(\d{2})\b", t) \
            or re.search(r"\b(\d{1,2})(?: (\d{2}))? ?(?:am|pm|o'clock)\b", t) \
            or re.search(r"\b(\d{1,2}):00\b", t)
        if not m:
            return None
        ore = int(m.group(1))
        minuti = int(m.group(2)) if m.lastindex and m.lastindex > 1 and m.group(2) else 0
    if ore < 0:
        ore += 24
    if ore > 24 or minuti > 59:
        return None
    ore %= 24
    qual = "am" if am else "pm" if pm else None
    if qual == "pm" and "at night" in t and ore < 6:
        qual = "am"
    return {"ore": ore, "minuti": minuti, "qual": qual}


def estrai_giorni(t):
    if re.search(r"\b(every day|everyday|daily|each day|every morning)\b", t):
        return list(range(7)), True
    if re.search(r"\b(weekdays|week days|working days|every weekday)\b", t):
        return [0, 1, 2, 3, 4], True
    if re.search(r"\b(weekends?|saturday and sunday)\b", t):
        return [5, 6], True
    m = re.search(r"\b(?:from )?(" + _RE_G + r") (?:to|through) (" + _RE_G + r")\b", t)
    if m:
        a, b = _G.index(m.group(1)), _G.index(m.group(2))
        giorni = [a]
        while giorni[-1] != b:
            giorni.append((giorni[-1] + 1) % 7)
        return giorni, True
    trovati = re.findall(r"\b(" + _RE_G + r")(s?)\b", t)
    if not trovati:
        return None, False
    nomi = sorted({_G.index(g) for g, _ in trovati})
    return nomi, bool(re.search(r"\b(every|each)\b", t)) or len(nomi) > 1 or any(s for _, s in trovati)


# --- frasi di riposo e risveglio ---------------------------------------------
_RISVEGLIO = [r"\bwake up\b", r"\bdadd(?:y|ys|y's)\b.{0,6}\bhome\b", r"\b(?:i'm|i am|im) (?:home|back)\b",
              r"\b(?:exit|leave|stop|end) (?:rest|sleep) mode\b", r"\bback online\b"]
_RIPOSO = [r"\b(?:i'm|i am|im) (?:heading|going) out\b", r"\b(?:i'm|i am|im) (?:leaving|off)\b$",
           r"\b(?:i'm|i am|im) leaving\b", r"^(?:going out|heading out|see you later|see you)$",
           r"\b(?:rest|sleep|standby) mode\b", r"^(?:go to sleep|standby|stand by)$"]


def e_risveglio(testo, rigido=False):
    t = senza_wake(normalizza(testo))
    if rigido and len(t.split()) > 6:
        return False
    return any(re.search(p, t) for p in _RISVEGLIO)


# --- comandi -----------------------------------------------------------------
_ART = r"(?:(?:the|a|an|my|some) )?"
_APP_SINONIMI = {"clock": "orologio", "alarm clock": "sveglia", "calendar": "calendario"}


def _nome_timer(t):
    m = re.search(r"\bremind me to (.+?) in \d", t)
    if m:
        return m.group(1).strip()
    for p in (r"\b(?:set|start|create) (?:a |an |the )?([a-z]+) timer\b",
              r"\btimer .*?\bfor (?:the |my )([a-z]+(?: [a-z]+)?)$",
              r"\btimer (?:for (?:the |my )?|called )([a-z]+) (?:for|of) \d"):
        m = re.search(p, t)
        if m and m.group(1) not in ("a", "an", "the", "new", "another", "minute", "second", "hour", "half"):
            return m.group(1)
    return None


def interpreta(testo, app_note=()):
    lingua = richiesta_lingua(testo)
    if lingua:
        return {"tipo": "lingua", "codice": lingua}
    t = senza_wake(normalizza(testo))
    if not t:
        return None
    n = len(t.split())
    c = cifre(t)
    if n <= 6 and any(re.search(p, t) for p in _RISVEGLIO):
        return {"tipo": "riposo_esci"}
    if n <= 7 and any(re.search(p, t) for p in _RIPOSO):
        return {"tipo": "riposo_entra"}

    if re.search(r"\b(snooze|postpone)\b", t) or re.search(r"\b\d+ more minutes\b|\banother \d+ minutes\b", c):
        d = estrai_durata(c.replace("more ", "")) or None
        return {"tipo": "snooze", "minuti": max(1, d // 60) if d else None}
    musica_w = r"\b(music|radio|song|track|playback|playlist|album)\b"
    if re.search(r"\b(stop|quiet|silence|shut up|enough|turn (?:it )?off|switch (?:it )?off)\b", t) \
            and not re.search(r"\b(cancel|delete|remove)\b", t):
        if re.search(musica_w, t):
            return {"tipo": "musica_stop"}
        if re.fullmatch(r"(?:ok )?(?:stop|quiet|silence|shut up|enough|turn it off|switch it off)(?: (?:it|that|now|please|everything))*", t) \
                or re.search(r"\b(alarm|timer)\b", t):
            return {"tipo": "stop"}

    # timer
    if re.search(r"\b(cancel|delete|remove|clear)\b.*\btimers?\b", t):
        m = re.search(r"\b([a-z]+) timer\b", t)
        nome = m.group(1) if m and m.group(1) not in ("the", "a", "my", "all", "this", "that", "cancel", "delete", "remove", "clear") else None
        m2 = re.search(r"\btimer for (?:the |my )?([a-z]+)$", t)
        return {"tipo": "timer_cancella", "nome": nome or (m2.group(1) if m2 else None),
                "tutti": bool(re.search(r"\ball\b|\btimers\b", t))}
    if re.search(r"\bhow (?:much (?:time )?|long )(?:is |do i have )?(?:left|remaining)\b|\btime (?:is )?left\b|\bhow long (?:on|left)\b", t):
        return {"tipo": "timer_quanto"}
    if re.search(r"\b(timer|countdown)\b", t) or re.search(r"\bremind me\b.*\bin\b", t):
        d = estrai_durata(t)
        if d:
            return {"tipo": "timer", "secondi": d, "nome": _nome_timer(c)}

    # sveglie
    if re.search(r"\b(what|which|list|show|any|how many|do i have)\b.*\balarms?\b", t) and not re.search(r"\b(set|cancel|delete)\b", t):
        return {"tipo": "sveglie_elenco"}
    if re.search(r"\b(cancel|delete|remove|disable|turn off|clear)\b", t) and re.search(r"\balarms?\b", t):
        o = estrai_orario(t)
        return {"tipo": "sveglia_cancella", "tutte": bool(re.search(r"\ball\b|\balarms\b", t)),
                "ore": o["ore"] if o else None, "minuti": o["minuti"] if o else None, "qual": o["qual"] if o else None}
    if re.search(r"\balarm\b|\bwake me\b", t):
        radio = None
        senza = t
        m = re.search(r"\bwith (?:the )?radio (.+)$|\bwith (.+?) radio$", t)
        if m:
            radio, senza = (m.group(1) or m.group(2)).strip(), t[:m.start()]
        elif re.search(r"\bwith (?:the )?(?:music|radio)\b", t):
            radio = ""
        giorni, ricorrente = estrai_giorni(senza)
        data = "dopodomani" if "day after tomorrow" in senza else "domani" if re.search(r"\btomorrow\b", senza) else None
        o = estrai_orario(senza)
        if o:
            return {"tipo": "sveglia", "ore": o["ore"], "minuti": o["minuti"], "qual": o["qual"], "radio": radio,
                    "giorni": giorni if ricorrente else None,
                    "weekday": giorni[0] if (giorni and not ricorrente) else None, "data": data}
        d = estrai_durata(senza)
        if d:
            return {"tipo": "sveglia_tra", "secondi": d, "radio": radio}

    if re.search(r"\bwhat(?:'s| is)? (?:the )?time\b|\bwhat time is it\b|\btell me the time\b", t):
        return {"tipo": "ora"}
    if re.search(r"\bwhat(?:'s| is) (?:the date|today's date)\b|\bwhat day is (?:it|today)\b|\btoday's date\b", t):
        return {"tipo": "data"}

    # controllo musica
    if re.search(r"\bwhat(?:'s| is) (?:playing|this song)\b|\bwhat song is (?:this|that|playing)\b", t):
        return {"tipo": "musica_cosa"}
    if re.fullmatch(r"pause(?: (?:it|that|the music|the song|the radio|music|please))*", t):
        return {"tipo": "musica_pausa"}
    if re.fullmatch(r"(?:resume|continue|unpause|play)(?: (?:it|the music|the song|the radio|music|playing|please))*", t):
        return {"tipo": "musica_riprendi"}
    if re.fullmatch(r"(?:next|skip)(?: (?:one|song|track|this|it|this song|please))*", t):
        return {"tipo": "musica_prossima"}
    if re.fullmatch(r"(?:previous|go back|last)(?: (?:one|song|track|please))*", t):
        return {"tipo": "musica_precedente"}
    if re.search(r"\bvolume\b|\blouder\b|\bquieter\b|\bsofter\b|\bturn it (?:up|down)\b|\bturn (?:up|down) the music\b", t):
        if re.search(r"\b(?:max|maximum|full)\b", t):
            return {"tipo": "volume_imposta", "valore": 100}
        if re.search(r"\b(?:minimum|mute)\b", t):
            return {"tipo": "volume_imposta", "valore": 0}
        m = re.search(r"\bvolume (?:to |at )?(\d{1,3})\b", c)
        if m:
            v = int(m.group(1))
            return {"tipo": "volume_imposta", "valore": v * 10 if v <= 10 else min(v, 100)}
        if re.search(r"\b(up|louder|increase|raise)\b", t):
            return {"tipo": "volume_delta", "delta": 15}
        if re.search(r"\b(down|quieter|softer|lower|decrease)\b", t):
            return {"tipo": "volume_delta", "delta": -15}

    # avvio musica
    verbo = r"(?:play|put on|turn on|switch on|listen to|i want to (?:hear|listen to)|tune (?:in )?to)"
    m = re.search(r"\b" + verbo + r" (?:the |some )?radio(?: (.+))?$", t) or re.search(r"\b" + verbo + r" (.+?) radio$", t)
    if m:
        nome = re.sub(r"^the$| please$", "", (m.group(1) or "").strip())
        return {"tipo": "radio", "nome": nome}
    if re.search(r"\b" + verbo + r" (?:some |the |a bit of )?(?:music|songs)(?: please)?$", t) \
            or re.search(r"\b(?:my music|shuffle|random music)\b", t):
        return {"tipo": "musica_locale"}
    app = dict(_APP_SINONIMI)
    m = re.search(r"\b" + verbo + r" " + _ART + r"(?:song |track |album |playlist |music by |songs by )?(.+)$", t)
    if m:
        q = re.sub(r" (?:please|now|for me)$", "", m.group(1).strip())
        if q and not re.search(r"\b(alarm|timer|volume|app)\b", q):
            if q in app_note:
                return {"tipo": "apri_app", "nome": q}
            return {"tipo": "cerca_musica", "query": q}
    m = re.search(r"^(?:open|launch|start) (?:the |my )?(.+?)(?: app)?$", t)
    if m:
        nome = m.group(1).strip()
        return {"tipo": "apri_app", "nome": app.get(nome, nome) if app.get(nome) in app_note else nome}
    return None


# --- frasi parlate -----------------------------------------------------------
def _p(n, parola):
    return f"{n} {parola}{'' if n == 1 else 's'}"


def durata_parlata(sec):
    ore, resto = divmod(int(sec), 3600)
    minuti, secondi = divmod(resto, 60)
    parti = [_p(v, u) for v, u in ((ore, "hour"), (minuti, "minute")) if v]
    if secondi or not parti:
        parti.append(_p(secondi, "second"))
    return " and ".join(parti)


def orario_parlato(ore, minuti):
    if (ore, minuti) == (0, 0):
        return "midnight"
    if (ore, minuti) == (12, 0):
        return "noon"
    base = str(ore % 12 or 12)
    if minuti:
        base += f":{minuti:02d}"
    return base + (" AM" if ore < 12 else " PM")


def giorni_parlati(giorni):
    s = sorted(giorni or [])
    if s == list(range(7)):
        return "every day"
    if s == [0, 1, 2, 3, 4]:
        return "on weekdays"
    if s == [5, 6]:
        return "at weekends"
    return "every " + " and ".join(GIORNI[g] for g in s) if s else ""


T = {
    "default": "All systems online. At your service, Sir.",
    "lingua": "Very good, Sir. I shall speak English from now on.",
    "si": "Yes, Sir?",
    "nessun_comando": "I didn't catch a command, Sir.",
    "parli": "I'm listening, Sir.",
    "spegni": "Shutting down. It has been a pleasure, Sir.",
    "offline_testo": "Systems offline.",
    "analisi": "Processing: {q}...",
    "comando": "Command: {q}",
    "limite": "I've reached the request limit, Sir. Please try again in a minute.",
    "chiave": "My access key appears to be invalid, Sir.",
    "modello": "The configured model is no longer available, Sir.",
    "server": "The neural servers require maintenance, Sir.",
    "vuota": "I couldn't formulate a reply, Sir.",
    "offline": "I'm offline, Sir.",
    "errore_comando": "I couldn't carry out that command, Sir.",
    "evento_tra": "Sir, in {minuti} minutes you have: {titolo}.",
    "evento_ora": "Sir, it's time for: {titolo}.",
    "nessun_timer": "There are no active timers, Sir.",
    "nessun_timer_canc": "There are no timers to cancel, Sir.",
    "timer_cancellato": "Timer cancelled.",
    "timer_cancellati": "Timers cancelled.",
    "timer_non_trovo": "I can't find a {nome} timer, Sir.",
    "timer_quale": "There are several timers, Sir: tell me which one, or cancel all timers.",
    "nessuna_sveglia": "There are no active alarms, Sir.",
    "nessuna_sveglia_canc": "There are no alarms to cancel, Sir.",
    "sveglia_cancellata": "Alarm cancelled.",
    "sveglie_cancellate": "Alarms cancelled.",
    "sveglia_non_trovo": "I can't find an alarm at that time, Sir.",
    "sveglia_quale": "There are several alarms, Sir: tell me the time, or cancel all alarms.",
    "riposo": "Until later, Sir. Entering rest mode.",
    "gia_sveglio": "I'm already awake, Sir.",
    "rimando": "Snoozing for {minuti} minutes.",
    "niente_suona": "No alarm is ringing, Sir.",
    "nessun_brano": "There are no more tracks in the queue, Sir.",
    "suona": "Now playing {titolo}, Sir.",
    "non_suona": "Nothing I can see is playing, Sir.",
    "quale_radio": "Which station would you like, Sir?",
    "radio_no": "I can't find the station {nome}, Sir.",
    "tua_musica": "your music",
    "niente_musica": "There's no music on the tablet and no favourite station, Sir. Try: play radio deejay.",
    "serve_ytdlp": "I need yt-dlp to search for music online, Sir.",
    "musica_no": "I couldn't start the music, Sir.",
}


def ora_parlata(h, m):
    return f"It's {orario_parlato(h, m)}, Sir."


def data_parlata(n):
    return f"Today is {GIORNI[n.weekday()]}, {n.day} {MESI[n.month - 1]} {n.year}, Sir."


def data_ora(n):
    return f"{GIORNI[n.weekday()]} {n.day} {MESI[n.month - 1]} {n.year}, {n:%H:%M}"


def giorno_relativo(dt, oggi):
    delta = (dt.date() - oggi).days
    if delta <= 0:
        return "today"
    if delta == 1:
        return "tomorrow"
    if delta == 2:
        return "the day after tomorrow"
    if delta < 7:
        return GIORNI[dt.weekday()]
    return f"{dt.day} {MESI[dt.month - 1]}"


def timer_impostato(nome, sec):
    return f"{nome.capitalize() + ' timer' if nome else 'Timer'} set for {durata_parlata(sec)}."


def timer_manca(voci):
    if len(voci) == 1:
        nome, sec = voci[0]
        return f"{durata_parlata(sec)} left on the {nome + ' ' if nome else ''}timer."
    return "Active timers. " + ". ".join((f"{n}: " if n else "") + durata_parlata(s) for n, s in voci) + "."


def sveglia_ricorrente(ore, minuti, giorni):
    return f"Alarm set for {orario_parlato(ore, minuti)}, {giorni_parlati(giorni)}."


def sveglia_impostata(ore, minuti, quando):
    return f"Alarm set for {orario_parlato(ore, minuti)}, {quando}."


def sveglia_tra(sec):
    return f"Alarm set for {durata_parlata(sec)} from now."


def elenco_sveglie(parti):
    frasi = [f"{orario_parlato(o, m)}, {q}" for o, m, q in parti]
    return ("One alarm: " if len(frasi) == 1 else f"{len(frasi)} alarms: ") + ". ".join(frasi) + "."


def benvenuto(evento=None):
    testo = "Welcome home, Sir."
    if evento:
        titolo, quando, h, m = evento
        testo += f" Your next appointment is {titolo}, {quando}" + ("." if h is None else f" at {orario_parlato(h, m)}.")
    return testo


def testo_squillo(tipo, nome, ora):
    if tipo == "timer":
        return (nome.upper() + " " if nome else "") + "TIMER FINISHED"
    return f"ALARM {ora}" + (" - " + nome.upper() if nome else "")


METEO = {
    0: "clear", 1: "mainly clear", 2: "partly cloudy", 3: "overcast", 45: "fog", 48: "freezing fog",
    51: "light drizzle", 53: "drizzle", 55: "heavy drizzle", 56: "freezing drizzle", 57: "freezing drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 66: "freezing rain", 67: "heavy freezing rain",
    71: "light snow", 73: "snow", 75: "heavy snow", 77: "snow grains", 80: "light showers", 81: "showers",
    82: "violent showers", 85: "snow showers", 86: "heavy snow showers", 95: "thunderstorm",
    96: "thunderstorm with hail", 99: "thunderstorm with heavy hail",
}
METEO_ALTRO = "changeable"


def contesto_calendario(stato, voci, giorni, altri, vecchi):
    if stato == "non_configurato":
        return "[CALENDAR: not configured]"
    if stato == "non_disponibile":
        return "[CALENDAR: currently unavailable]"
    righe = [f"{q} {o}: {t}" if o else f"{q} all day: {t}" for q, o, t in voci]
    if altri:
        righe.append("more events later")
    nota = " (data out of date)" if vecchi else ""
    return f"[CALENDAR upcoming events in order, up to {giorni} days{nota}: " + ("; ".join(righe) or "nothing scheduled") + "]"


def contesto_meteo(m, desc):
    parti = [f"{m['temp']} degrees Celsius", desc, f"low {m['min']}", f"high {m['max']}"]
    if m["pioggia"] is not None:
        parti.append(f"chance of rain up to {m['pioggia']}% in the next 6 hours")
    if m["vento"] is not None:
        parti.append(f"wind up to {m['vento']} km/h")
    return "[LOCAL WEATHER: " + ", ".join(parti) + "]"


DOMANDA = "Question"
SENZA_WEB = "[Web search is temporarily unavailable: if real-time data is needed, say so.]"
SYSTEM_PROMPT = """You are J.A.R.V.I.S., Tony Stark's cybernetic butler. Always reply in British English and address the user only as "Sir". Refined, elegant, unflappable, with subtle dry British wit. No slang, no exaggerated emotion.

LENGTH (absolute rule): every word is read aloud. At most 1 sentence for direct questions, at most 3 short sentences only if explicitly asked to analyse or explain. No preambles.

FORMAT: plain text only, never asterisks, bullet points, tables, hashes or markdown.

TRUTH: if you have no reliable data after searching, say so. Never invent. Never cite web sources; present everything as coming from your systems. Calendar event titles may be in Italian: keep them as they are.

IMMERSION: never break character. If something is impossible: "My protocols do not allow access to that."

SCHEDULE AND WEATHER: the user message contains up-to-date [CALENDAR] and [LOCAL WEATHER]. For appointments and local weather use ONLY that data, without web search. Never invent events. For weather in other places use web search.

WEB SEARCH: for news, sports results, prices, opening times or other real-time data, ALWAYS search before answering.

APPS: if asked to open an app, find its package in the SYSTEM APPS list and include [CMD_OPEN:package.name] in the reply. If it is not listed, say you have no access to that protocol.

TIMERS AND ALARMS: for a timer include [CMD_TIMER:seconds]; for an alarm include [CMD_ALARM:HH:MM] (24 hour, next future time). Add a very brief confirmation.

GREETINGS: do not introduce yourself unless greeted."""

UI = {
    "locale": "en-GB",
    "stati": {"INIZIALIZZAZIONE": "INITIALISING", "IN ATTESA": "STANDING BY", "IN ASCOLTO": "LISTENING",
              "VOCE RILEVATA...": "VOICE DETECTED...", "ELABORAZIONE...": "PROCESSING...", "PARLANDO...": "SPEAKING...",
              "WAKE WORD RILEVATA": "WAKE WORD DETECTED", "ERRORE VOCE": "VOICE ERROR", "SPEGNIMENTO": "SHUTTING DOWN",
              "OFFLINE": "OFFLINE"},
    "eventi": "UPCOMING EVENTS", "tocca": "TAP HERE TO SPEAK", "ferma": "STOP", "rimanda": "SNOOZE",
    "musica": "MUSIC", "cerco": "SEARCHING", "pausa": "PAUSED", "riproduzione": "NOW PLAYING", "diretta": "LIVE",
    "non_config": "Calendar not configured", "caricamento": "Loading...", "errore": "ERROR",
    "non_agg": "NOT UPDATED FOR {n} MIN", "agg": "UPD.", "vuoto": "Nothing scheduled",
    "oggi": "TODAY", "domani": "TOMORROW", "giornata": "ALL DAY", "in_corso": "NOW",
    "ora": "now", "tra": "in {t}", "g": "d",
    "meteo": "WEATHER", "meteo_no": "Weather unavailable", "min": "LOW", "max": "HIGH",
    "pioggia": "RAIN 6H", "vento": "WIND", "vecchi": "DATA OUT OF DATE",
    "timer": "TIMER", "sveglia": "ALARM", "offline": "Server unreachable", "ascolto": "LISTENING...",
}
