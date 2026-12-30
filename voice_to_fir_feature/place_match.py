"""
Turns what the speech model heard into a real place from places.json, comparing by sound, so that
"Shakardara" finds Sakkardara. Unsure -> up to three choices. No such place -> nothing.
Surnames are only ever suggested: a rare name must stay as it was said.
"""
import functools
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACES = json.loads((HERE / 'places.json').read_text(encoding='utf-8'))
SURNAMES = json.loads((HERE / 'surnames.json').read_text(encoding='utf-8'))['surnames']
EVERYDAY = json.loads((HERE / 'everyday_words.json').read_text(encoding='utf-8'))['words']
LETTER = r'A-Za-z\u0900-\u097F'

# Every district of India by the name shown. Bilaspur is in two states, so there the state is part of that name
_TIMES = Counter(n for s in PLACES.values() for n in s['districts'])
DISTRICTS = {f"{n} ({s['name']})" if _TIMES[n] > 1 else n: {**d, 'name': n}
             for s in PLACES.values() for n, d in s['districts'].items()}

SURE, MAYBE, CLEAR_LEAD = .84, .68, .05

# Words around a place name that are not part of it
_FILLER = set('''police station thana thane ps district dist city is my the in at of from it name this under jila zila
    पुलिस पोलीस स्टेशन थाना थाने ठाणे ठाण्यात जिला जिले जिल्हा शहर मेरा मेरी मेरे माझा माझे माझी है हैं आहे का की के में मध्ये से हूं हूँ नाम नाव
    यह हे मैं मी'''.split())
_CRIME = {w.lower() for said in EVERYDAY.values() for text in said for w in re.findall(r'[\w\u0900-\u097F]+', text)}
_CRIME |= set('''chori chor theft loot robbery chain snatching murder rape threat attack marpit chaku
    चोरी चोर लूट लुट डकैती चेन चैन स्नैचिंग मर्डर हत्या खून बलात्कार धमकी मारपीट मारहाण हमला चाकू'''.split())

_CONSONANT = dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',
                      'k kh g gh n ch ch j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l'.split()))
_CONSONANT.update({'\u095c': 'r', '\u095d': 'rh'})  # ड़ and ढ़ as one character each
_VOWEL = dict(zip('अआइईउऊऋएऐओऔऑॲऍ', 'a a i i u u ri e e o o o e e'.split()))
_SIGN = dict(zip('ािीुूृेैोौॉॅ', 'a i i u u ri e e o o o e'.split()))


def latin(text):
    """Devanagari to Latin letters, dropping the silent 'a' at the end of a word."""
    text = text.replace('\u0921\u093c', '\u095c').replace('\u0922\u093c', '\u095d').replace('\u093c', '')
    out = []
    for word in text.split():
        said, i = '', 0
        while i < len(word):
            letter = word[i]
            i += 1
            if letter in _CONSONANT:
                said += _CONSONANT[letter]
                after = word[i:i + 1]
                if after in _SIGN:
                    said, i = said + _SIGN[after], i + 1
                elif after == '्':
                    i += 1
                elif i < len(word):
                    said += 'a'
            elif letter in 'ंँ':
                said += 'n'
            else:
                said += _VOWEL.get(letter, letter if letter.isascii() else '')
        out.append(said)
    return ' '.join(out)


_SAME = [('chh', 'C'), ('ch', 'C'), ('sh', 's'), ('ph', 'f'), ('ck', 'k'), ('kh', 'k'), ('gh', 'g'), ('jh', 'j'), ('th', 't'),
         ('dh', 'd'), ('bh', 'b'), ('x', 'ks'), ('z', 'j'), ('q', 'k'), ('w', 'v'), ('c', 'k'), ('ee', 'i'), ('ea', 'i'), ('oo', 'u'),
         ('aa', 'a'), ('ai', 'e'), ('ay', 'e'), ('ei', 'e'), ('au', 'o'), ('aw', 'o'), ('ou', 'o'), ('ow', 'o'), ('y', 'i')]


@functools.lru_cache(maxsize=60000)
def sound(text):
    """The same key for spellings that sound alike: Sakkardara, Shakardara, सक्करदरा -> sakardara"""
    key = re.sub(r'[^a-z]', '', latin(text.lower()))
    for a, b in _SAME:
        key = key.replace(a, b)
    key = re.sub(r'n(?=[pb])', 'm', key)
    return re.sub(r'(.)\1+', r'\1', key)


_NEAR = {frozenset(p): c for c, pairs in {.3: 'ie ou ae ao', .4: 'bv dr dt mn', .5: 'gk fp rl td', .6: 'sC jC js'}.items()
         for p in pairs.split()}


def _swap(a, b):
    if a == b:
        return 0
    return _NEAR.get(frozenset(a + b), .55 if a in 'aeiou' and b in 'aeiou' else 1)


def _drop(a):
    return .25 if a == 'a' else .35 if a == 'h' else .5 if a in 'reiou' else .9  # 'Burdi' is often heard as 'badi'


@functools.lru_cache(maxsize=200000)
def alike(a, b):
    """1 = the same sound, 0 = nothing in common"""
    if not a or not b:
        return 0
    if abs(len(a) - len(b)) > max(len(a), len(b)) / 2:
        return 0
    row = [0]
    for y in b:
        row.append(row[-1] + _drop(y))
    for x in a:
        new = [row[0] + _drop(x)]
        for j, y in enumerate(b):
            new.append(min(row[j] + _swap(x, y), row[j + 1] + _drop(x), new[j] + _drop(y)))
        row = new
    return max(0, 1 - row[-1] / max(len(a), len(b)))


_CRIME_SOUNDS = {sound(w) for w in _CRIME if len(sound(w)) > 2}


@functools.lru_cache(maxsize=20000)
def _crime(key):
    """How much this sounds like a word about a crime, 0 if hardly"""
    best = max(alike(key, c) for c in _CRIME_SOUNDS)
    return best if best >= .85 else 0


def _spellings(entry):
    plain = re.sub(r'\s*\(.*?\)', '', entry['name'])  # 'Khandwa (East Nimar)' is said as 'Khandwa'
    return [s for s in dict.fromkeys([entry['name'], plain, entry['show'], entry.get('local'), *entry['also']]) if s]


def _districts(state):
    return PLACES.get(state, {}).get('districts', {}) if state else DISTRICTS


@functools.lru_cache(maxsize=256)
def entries(kind, state='', district=''):
    """The places an answer can be. No state: all of India. No district: every station."""
    here = _districts(state)
    if kind == 'district':
        return [{'name': d.get('name', n), 'also': d['also'], 'show': n} for n, d in here.items()]
    found = []
    for name in ([district] if district else here):
        own = [name, *here.get(name, {}).get('also', [])]  # 'Kotwali Jaipur' is also just 'Kotwali'
        for s in here.get(name, {}).get('stations', []):
            short = [t for o in own for n in (s['name'], s['local']) if (t := n.replace(o, '').strip()) and t != n]
            found.append({**s, 'also': [*s.get('also', []), *short]})
    times = Counter(s['name'] for s in found)
    # Two stations of one name (Kotwali) are told apart by their police unit
    return [{**s, 'show': f"{s['name']} ({s['unit']})" if times[s['name']] > 1 or not district else s['name']} for s in found]


@functools.lru_cache(maxsize=64)
def _towns(state):
    """The sound of a town without its a's (किशनगढ़ and Kishangarh differ in one) -> its full sound and district"""
    out = {}
    for name, d in _districts(state).items():
        for town in d['towns']:
            out.setdefault(sound(town).replace('a', ''), []).append((sound(town), name))
    return out


def _parts(heard):
    """Every run of words in it that could be a name: (its sound, how much to take off, how like a crime word)"""
    words = re.findall(r'[\w\u0900-\u097F]+', heard.lower())
    parts = []
    for i in range(len(words)):
        for j in range(i + 1, min(i + 7, len(words)) + 1):
            # Words left out count against a part: 'Mahila Thana Khairthal' is not the station 'Khairthal'
            left = sum(w not in _FILLER for w in words[:i] + words[j:])
            if any(w not in _FILLER for w in words[i:j]) or j - i == len(words):
                key = sound(' '.join(words[i:j]))
                parts.append((key, min(.2 * left, .4), _crime(key)))
    return parts


def _best(heard, among):
    parts, scored = _parts(heard), {}
    for e in among:
        score = 0
        for key in map(sound, _spellings(e)):
            for part, less, crime in parts:
                near = alike(part, key)
                # Closer to a crime word than to the place: 'chori' is never taken as Churu
                score = max(score, min(near - .1, SURE - .01) - less if near < 1 and crime >= near else near - less)
        scored[e['show']] = max(score, scored.get(e['show'], 0))
    return sorted(scored.items(), key=lambda x: -x[1])


def closest(guesses, kind, state='', district='', count=25):
    """The places that sound most like any of the guesses"""
    among = entries(kind, state, district)
    each = [dict(_best(g, among)) for g in guesses]
    return sorted(among, key=lambda e: -max((scores[e['show']] for scores in each), default=0))[:count]


def _agrees(unhinted, among, name):
    """Does what was heard without showing the model any names also say this place, and no other, and no crime word?"""
    scores = {}
    for g in unhinted:
        for n, score in _best(g, among):
            scores[n] = max(score, scores.get(n, 0))
    keys = [sound(s) for e in among if e['show'] == name for s in _spellings(e)]
    if any(crime and not less and crime >= max(alike(part, k) for k in keys) for g in unhinted for part, less, crime in _parts(g)):
        return False
    own = scores.pop(name, 0)
    return own >= .65 and own - max(scores.values(), default=0) >= CLEAR_LEAD


def find_place(heard, kind, state='', district='', unhinted=None, among=None):
    """
    heard: the words, or the speech model's best guesses in order. kind: 'district' or 'station'.
    unhinted: guesses made without showing the model the list. In a noisy room it can read a name out
    of the list that nobody said, so a sure match must sound right here too.
    among: the entries to look at, when the closest ones are already known.
    -> {'value': sure match or '', 'choices': [up to three names]}
    """
    guesses = [g for g in ([heard] if isinstance(heard, str) else heard) if g.strip()]
    among = among or entries(kind, state, district)
    if not guesses or not among:
        return {'value': '', 'choices': []}
    each = [dict(_best(g, among)) for g in guesses]
    ranked = sorted(((max(scores[n] for scores in each), n) for n in each[0]), key=lambda x: -x[0])
    # The first guess decides alone; a later one may only settle it when the first already sounded close
    for scores, least in ((each[0], SURE), (dict((n, score) for score, n in ranked), .9)):
        (name, score), *rest = sorted(scores.items(), key=lambda x: -x[1])
        if score >= least and each[0][name] >= .72 and (not rest or score - rest[0][1] >= CLEAR_LEAD):
            if unhinted is None or _agrees(unhinted, among, name):
                return {'value': name, 'choices': []}
    choices = [n for score, n in ranked[:3] if score >= MAYBE]
    if kind == 'district':  # a town was said: offer its district
        said = [n for key, less, crime in _parts(guesses[0]) if not less and not crime
                for town, n in _towns(state).get(key.replace('a', ''), []) if alike(key, town) >= .9]
        strong = [n for score, n in ranked if score >= SURE]
        choices = list(dict.fromkeys(strong + said))[:3] or choices
    return {'value': '', 'choices': choices}


def place_in_text(text, kind, state, district=''):
    """The district or station named in a full statement, next to a word such as 'district' or 'थाना'; '' if unsure"""
    cue = {'district': r'district|dist|जिल्हा|जिल्ह्यात|जिला|जिले', 'station': r'police station|पोलीस स्टेशन|पोलीस ठाणे|पुलिस थाना|थाना|थाने'}[kind]
    for m in re.finditer(rf'(?<![{LETTER}])(?:{cue})(?![{LETTER}])', text, re.I):
        before = re.split(r'[.,।]', text[:m.start()])[-1].split()[-3:]
        after = re.split(r'[.,।]', text[m.end():])[0].split()[:4]
        tries = [before[i:] for i in range(len(before))] + [after[:i] for i in range(len(after), 0, -1)]
        for words in tries:
            if found := find_place(' '.join(words), kind, state, district)['value']:
                return found
    return ''


def suggest_surnames(*guesses):
    """Other spellings for the last word of a name. Never a replacement: the officer chooses."""
    words = [w for w in ((g.split() or [''])[-1].strip('.,।?!') for g in guesses) if w]
    if not words or words[0] in SURNAMES:
        return []
    scored = {}
    for i, w in enumerate(dict.fromkeys(words)):
        for n in SURNAMES:
            if n.isascii() == w.isascii():
                scored[n] = max(scored.get(n, 0), alike(sound(w), sound(n)) - .02 * i)
    return [n for n, score in sorted(scored.items(), key=lambda x: -x[1])[:3] if score >= .7]
