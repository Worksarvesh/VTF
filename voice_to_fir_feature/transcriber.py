"""
Dedicated Faster-Whisper Transcriber Engine for Voice-to-FIR System.
Uses 'small' model (int8 quantized) with dynamic volume normalization,
VAD speech filtering, and hints that depend on the box being filled.
Hindi, and names in every language, are heard by the Hindi Vosk model, which knows Indian names and words far better.
"""

import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

try:
    from .law_search import EVERYDAY
    from .normalizer import normalize_intake_text
    from .place_match import SURNAMES, alike, closest, entries, find_place, latin, sound, suggest_surnames
except (ImportError, ValueError):
    from law_search import EVERYDAY
    from normalizer import normalize_intake_text
    from place_match import SURNAMES, alike, closest, entries, find_place, latin, sound, suggest_surnames

_model_lock = threading.Lock()
_whisper_model = None
_hindi_model = None
HINDI_MODEL = Path(__file__).resolve().parent.parent / 'models' / 'vosk-model-small-hi-0.22'

# For the full statement only. No names, numbers or dates here: they can come back as the answer.
STATEMENT_HINTS = {
    "mr": "प्रथम खबर अहवाल, एफआयआर, कलम, तक्रारदार, पत्ता, आरोपी अज्ञात इसम, चोरी, जबरी चोरी, मुद्देमाल, पंचनामा, पोलीस स्टेशन.",
    "hi": "प्रथम सूचना रिपोर्ट, एफआईआर, शिकायतकर्ता, घटनास्थल, आरोपी अज्ञात, चोरी, स्नैचिंग, सामान की कीमत, धारा, थाना.",
}

# Words the model should expect, from the acts data. English only: there are
# no Marathi or Hindi recordings yet to check that it helps there too.
WORD_HINTS = {"en": ", ".join(
    [said[0] for said in EVERYDAY.values() if said[0].isascii()] + ["panchanama", "panchas", "muddemal"])}

PLACE_FIELDS = {"district": "district", "policeStation": "station"}
DIGIT_FIELDS = {"phone": 10, "uidNo": 12}
NAME_FIELDS = ("complainantName", "fatherOrHusbandName")
SHORT_FIELDS = (*PLACE_FIELDS, *DIGIT_FIELDS, *NAME_FIELDS, 'gender')
# Names of people and places are the same words in every language here, so the Hindi model hears them in all of them.
# There is no Marathi model of this kind.
HINDI_MODEL_IN_ENGLISH = (*PLACE_FIELDS, *NAME_FIELDS, 'gender')
HINDI_MODEL_IN_MARATHI = (*HINDI_MODEL_IN_ENGLISH, *DIGIT_FIELDS, 'address', 'placeOfOccurrence', 'ioName')
GENDER = {'Male': 'male man boy मेल पुरुष आदमी मर्द लड़का मुलगा माणूस', 'Female': 'female woman lady girl फीमेल लेडी महिला स्त्री औरत लड़की मुलगी बाई',
          'Other': 'other transgender अन्य इतर किन्नर तृतीयपंथी'}


def place_hints(places, lang):
    """The names the answer can be, in the script of the language spoken. The model keeps about 220 tokens."""
    names = []
    for e in places:
        local = [n for n in [e.get('local'), *e['also']] if n and not n.isascii()]
        names.append(local[0] if local and lang != 'en' else e['name'])
    return ', '.join(names)[:700]


def name_only(text):
    """'मेरा नाम रमेश वर्मा है' -> 'रमेश वर्मा'"""
    return re.sub(r'^(?:.*\s)?(?:नाम|नाव|नेम इज|name is)(?:\s+|$)|\s+(?:है|हैं|हे|आहे|हूं|हूँ)[.।]?$', '', text, flags=re.I)


def understand(guesses, field, state, district, unhinted=None, lang='mr', among=None):
    """guesses: the model's best guesses in order -> {'value', 'choices', 'sure'}: what this box may take"""
    raw = guesses[0] if guesses else ''
    if field in PLACE_FIELDS:
        kind = PLACE_FIELDS[field]
        if not entries(kind, state, district):  # no list for this place yet: keep the words, the officer checks
            return {'value': raw, 'choices': [], 'sure': False}
        found = find_place(guesses, kind, state, district, unhinted, among)
        if kind == 'station' and district and not found['value']:  # it may be a station of another district
            other = find_place((unhinted or guesses)[:1], kind, state)['value']
            here = {f"{e['name']} ({e['unit']})" for e in entries(kind, state, district)}
            found['choices'] = [*found['choices'][:2], other] if other and other not in here else found['choices']
        return {**found, 'sure': bool(found['value'])}
    if field == 'gender':
        score, value = max(((alike(sound(w), sound(k)), v) for g in guesses for w in g.split() for v, known in GENDER.items()
                            for k in known.split()), default=(0, ''))
        return {'value': value if score >= .9 else '', 'choices': [], 'sure': score >= .9}
    if field in DIGIT_FIELDS:
        numbers = [re.sub(r'\D', '', normalize_intake_text(g)) for g in guesses]
        fits = [n for n in dict.fromkeys(numbers) if len(n) == DIGIT_FIELDS[field] and (field != 'phone' or n[0] in '6789')]
        sure = bool(fits) and fits[0] == numbers[0]
        return {'value': fits[0] if sure else '', 'choices': [] if sure else fits[:3], 'sure': sure}
    if field in NAME_FIELDS:
        text, *more = [name_only(normalize_intake_text(g, field, lang)) for g in guesses] or ['']
        if lang == 'en':
            text = latin(text).title()
        words = text.split()
        # A surname the first model left out is added, one it heard differently is replaced
        first = words if more and len(more[0].split()) > len(words) else words[:-1]
        return {'value': text, 'choices': [' '.join([*first, s]) for s in suggest_surnames(text, *more)] if text else [], 'sure': bool(text)}
    text = normalize_intake_text(raw, field, lang)
    return {'value': text, 'choices': [], 'sure': bool(text)}


def get_hindi_model():
    """The Vosk model, or None when it is not installed: Whisper then hears Hindi too"""
    global _hindi_model
    with _model_lock:
        if _hindi_model is None:
            try:
                import vosk
                vosk.SetLogLevel(-1)
                _hindi_model = vosk.Model(str(HINDI_MODEL))
            except Exception as e:
                print(f"[!] No Hindi model in {HINDI_MODEL} ({e}). Whisper is used, which is much weaker on names.")
                _hindi_model = False
    return _hindi_model or None


def listen_hindi(audio, speech):
    """The words heard by the Hindi model. A long statement is cut at pauses and its parts are heard side by side."""
    from vosk import KaldiRecognizer
    cuts = [max(0, speech[0]['start'] - 4800)]
    for this, after in zip(speech, speech[1:]):
        if this['end'] - cuts[-1] > 15 * 16000:
            cuts.append((this['end'] + after['start']) // 2)
    ends = [*cuts[1:], speech[-1]['end'] + 8000]

    def hear(piece):
        listener = KaldiRecognizer(get_hindi_model(), 16000)
        listener.AcceptWaveform((np.clip(piece, -1, 1) * 32767).astype('<i2').tobytes())
        return json.loads(listener.FinalResult())['text']

    with ThreadPoolExecutor(6) as pool:
        return ' '.join(filter(None, pool.map(hear, [audio[a:b] for a, b in zip(cuts, ends)])))


def listen_short(audio, lang, hints=None):
    """
    One short answer -> (the model's five best guesses, the same without the hints).
    hints: makes the hint text from the first, unhinted guesses.
    The model normally reads 30 seconds of sound however short the clip is. Giving it only what was
    recorded is about five times faster, which is what lets the mic stop by itself.
    """
    from faster_whisper.audio import pad_or_trim
    from faster_whisper.tokenizer import Tokenizer
    model = get_whisper_model()
    words = Tokenizer(model.hf_tokenizer, True, task='transcribe', language=lang)
    frames = min(3000, max(600, len(audio) // 160 + 50))
    sound = model.encode(pad_or_trim(model.feature_extractor(audio), frames))
    start = [*words.sot_sequence, words.no_timestamps]

    def guess(before):
        result = model.model.generate(sound, [before + start], beam_size=5, num_hypotheses=5,
                                      max_length=len(before + start) + 48)[0]
        return list(dict.fromkeys(g for ids in result.sequences_ids if (g := words.decode(ids).strip())))

    plain = guess([])
    hinted = guess([words.sot_prev, *words.encode(' ' + hints(plain))[:200]]) if hints and plain else plain
    return hinted, plain


def get_whisper_model():
    """Thread-safe lazy-loading of Faster-Whisper model."""
    global _whisper_model
    if _whisper_model is None:
        with _model_lock:
            if _whisper_model is None:
                import faster_whisper
                print("[+] Loading Faster-Whisper Small model on CPU (int8, 6 threads)...")
                _whisper_model = faster_whisper.WhisperModel(
                    "small",
                    device="cpu",
                    compute_type="int8",
                    cpu_threads=6
                )
                print("[+] Faster-Whisper Small loaded successfully!")
    return _whisper_model

def transcribe_audio_pcm(audio_bytes: bytes, lang: str = "mr", target_field: str = "",
                         state: str = "", district: str = "", last: str = "") -> dict:
    """
    Transcribes 16kHz 16-bit mono PCM audio with dynamic normalization and prompt conditioning.
    Returns:
        {"text": normalized_text, "raw": raw_text, "value": what the box takes, "choices": names to pick from,
         "done": True when the mic can stop}
    `last` is the value of the check before this one: in a crowd there is no silence to wait for, so
    the same answer twice also counts as finished.
    """
    nothing = {"text": "", "raw": "", "value": "", "choices": [], "done": False}
    if len(audio_bytes) < 3000:
        return nothing

    if audio_bytes.startswith(b'RIFF') and len(audio_bytes) > 44:
        pcm_bytes = audio_bytes[44:]
    else:
        pcm_bytes = audio_bytes

    audio_np = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
    if len(audio_np) == 0:
        return nothing

    # Dynamic Audio Normalization: Boost faint speech signals so Whisper receives loud, clear audio
    peak = float(np.max(np.abs(audio_np)))
    if 0.01 < peak < 0.65:
        audio_np = audio_np * (0.85 / peak)

    w_lang = "mr" if lang == "mr" else ("hi" if lang == "hi" else ("en" if lang == "en-in" else lang))

    from faster_whisper.vad import VadOptions, get_speech_timestamps
    hindi = (w_lang == 'hi' or target_field in {'mr': HINDI_MODEL_IN_MARATHI, 'en': HINDI_MODEL_IN_ENGLISH}.get(w_lang, ())) and get_hindi_model()
    speech = hindi or target_field in SHORT_FIELDS
    speech = speech and get_speech_timestamps(audio_np, VadOptions(min_silence_duration_ms=500))
    said = [words] if hindi and speech and (words := listen_hindi(audio_np, speech)) else []

    if target_field in SHORT_FIELDS:
        if not speech:
            return nothing
        quiet = (len(audio_np) - speech[-1]['end']) / 16000
        guesses, found = said, understand(said, target_field, state, district, lang=w_lang)
        # Whisper is asked too when that is not enough: a place not found, or a surname that may need other spellings
        if not found['sure'] or target_field in NAME_FIELDS and found['value'].split()[-1] not in SURNAMES:
            place = target_field in PLACE_FIELDS and bool(entries(PLACE_FIELDS[target_field], state, district))
            near = []

            def hints(plain):
                near.extend(closest(plain[:3], PLACE_FIELDS[target_field], state, district))
                return place_hints(near, w_lang)

            # Without the quiet around the words: Whisper makes up words for it
            words_only = audio_np[max(0, speech[0]['start'] - 4800):speech[-1]['end'] + 8000]
            hinted, plain = listen_short(words_only, w_lang, hints if place else None)
            first = found['choices'] if place else []
            guesses = hinted if place and hinted else [*hinted, *said] if target_field in DIGIT_FIELDS else [*said, *hinted]
            found = understand(guesses, target_field, state, district, [*said, *plain], w_lang, near)
            if place and not found['value']:  # a scrap heard by the first model must not push out better names
                found['choices'] = list(dict.fromkeys([*found['choices'], *first]))[:3]
        # People pause between two names or groups of digits, so those wait a little longer
        enough = .6 if target_field in PLACE_FIELDS else 1.2
        done = quiet > enough or found['value'] == last if found.pop('sure') else bool(guesses) and quiet > 2
        raw = (guesses if w_lang == 'en' and guesses else said or guesses or [''])[0]
        return {"text": found['value'], "raw": raw, **found, "done": done}

    if hindi:
        text = normalize_intake_text(said[0], target_field, w_lang) if said else ''
        return {"text": text, "raw": said[0] if said else '', "value": text, "choices": [], "done": False}

    segments, _ = get_whisper_model().transcribe(
        audio_np,
        language=w_lang,
        initial_prompt=STATEMENT_HINTS.get(w_lang) if target_field == "firContents" else None,
        hotwords=WORD_HINTS.get(w_lang) if target_field == "firContents" else None,
        beam_size=5,
        temperature=(0.0, 0.4),
        repetition_penalty=1.1,  # without it one sign could be written over and over for a minute
        condition_on_previous_text=False,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=700, speech_pad_ms=300)
    )
    raw_text = " ".join([s.text for s in segments]).strip()
    text = normalize_intake_text(raw_text, target_field, w_lang)
    return {"text": text, "raw": raw_text, "value": text, "choices": [], "done": False}
