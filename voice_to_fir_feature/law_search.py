"""
Finds sections in the PMS acts data (law_data.json, made by build_law_data.py).
It learns from that data which words mark which section (BM25), so a rare word such as
"firearm" counts more than a common one. everyday_words.json links what people say in
English, Hindi and Marathi to the words of the Acts.
"""
import collections
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAWS = json.loads((HERE / 'law_data.json').read_text(encoding='utf-8'))
EVERYDAY = json.loads((HERE / 'everyday_words.json').read_text(encoding='utf-8'))['words']

LETTER = r'A-Za-z\u0900-\u097F'
_OFFENCE = re.compile(r'punish|imprison|penalt|liable to|with fine|shall be guilty|offence relating', re.I)
_COMMON = set('the an of or and to in for by with any is was be shall which on at my me he she his her their who '
              'from under this that act such as it not we they'.split())


def starts_word(word, text):
    """True if `word` begins a word of `text` (Indian word endings may follow). Both lower case."""
    return re.search(f'(?<![{LETTER}])' + re.escape(word), text) is not None


def _words(text):
    return [re.sub(r'(ing|ies|es|s|ed)$', '', w) for w in re.findall(r'[a-z]+', text.lower())
            if len(w) > 2 and w not in _COMMON]


def _full_text(s):
    return ' '.join([s['title'], *(text for _, text in s['subs'])])


# The title says best what a section is about, so it counts three times
_DOCS = [collections.Counter(_words(f"{s['title']} {s['title']} {s['act']} {_full_text(s)}")) for s in LAWS]
_LENGTHS = [sum(d.values()) for d in _DOCS]
_AVERAGE = sum(_LENGTHS) / len(_LENGTHS)
_FOUND_IN = collections.Counter(w for d in _DOCS for w in d)
# BNS offences are suggested by legal_db.py; the data has only their titles
_OFFENCES = [i for i, s in enumerate(LAWS) if 'NYAYA SANHITA' not in s['act'].upper() and _OFFENCE.search(_full_text(s))]


def _rank(words, among):
    words = [w for w in set(words) if w in _FOUND_IN]
    scores = []
    for i in among:
        doc, score = _DOCS[i], 0
        for w in words:
            if w in doc:
                rare = math.log(1 + (len(LAWS) - _FOUND_IN[w] + .5) / (_FOUND_IN[w] + .5))
                score += rare * doc[w] * 2.2 / (doc[w] + 1.2 * (.25 + .75 * _LENGTHS[i] / _AVERAGE))
        if score:
            scores.append((score, i))
    return sorted(scores, key=lambda x: (-x[0], x[1]))


def _as_result(s, triggers):
    """Same keys as a legal_db.py section. The Acts data does not say cognizable or bailable."""
    punishment = next((t for _, t in s['subs'] if re.search('punish|imprison|fine', t, re.I)), '')
    return {'act': s['act'], 'section': s['section'], 'sub_section': '', 'title': s['title'],
            'title_mr': '', 'title_hi': '', 'ipc_equivalent': '', 'cognizable': 'Cognizable? Check',
            'bailable': 'Bailable? Check', 'punishment': punishment or 'See the Act',
            'description': _full_text(s), 'keywords': [], 'trigger_keywords': triggers}


def _heard(text):
    """[(words of the Acts, the everyday word heard)]"""
    text = text.lower()
    found = []
    for law_words, said in EVERYDAY.items():
        hit = next((w for w in said if starts_word(w.lower(), text)), None)
        if hit:
            found.append((law_words, hit))
    return found


def suggest(text, limit=3):
    """Offences outside the BNS. Nothing when no known everyday word is heard: a wrong section is worse than none."""
    heard = _heard(text)
    ranked = _rank(_words(' '.join(law_words for law_words, _ in heard)), _OFFENCES)
    triggers = [w for _, w in heard][:3]
    return [_as_result(LAWS[i], triggers) for score, i in ranked[:limit] if score >= .6 * ranked[0][0]]


def search(query, limit=15):
    """Any section, by number, words of the Act or an everyday word."""
    number = re.search(r'\b\d+[A-Za-z]{0,2}\b', query)
    ranked = _rank(_words(query + ' ' + ' '.join(law_words for law_words, _ in _heard(query))), range(len(LAWS)))
    if number:
        same = [x for x in ranked if LAWS[x[1]]['section'].lower() == number.group().lower()]
        ranked = same + [x for x in ranked if x not in same]
    return [_as_result(LAWS[i], []) for _, i in ranked[:limit]]
