"""
Makes places.json from the saved official pages in sources/.  Run: python build_places.py
- igod_places.json: every state, district and sub-district (government directory igod.gov.in)
- rajasthan_police_stations: all stations of Rajasthan, English and Hindi (police.rajasthan.gov.in, saved copy)
- nagpur_city_police, nashik_rural_police: stations from their own official sites
Other states have districts and towns but no stations yet; add a reader below for each new source.
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = HERE / 'sources'

# Older or fuller names people still say
ALSO = {'Ganganagar': ['Sri Ganganagar', 'श्री गंगानगर'], 'Beed': ['Bid', 'बीड'],
        'Chhatrapati Sambhajinagar': ['Sambhajinagar', 'Aurangabad', 'औरंगाबाद'], 'Dharashiv': ['Osmanabad', 'उस्मानाबाद'],
        'Ahilyanagar': ['Ahmednagar', 'अहमदनगर']}
# What people call a station when it is not its name
STATION_ALSO = {'Sitabuldi': ['Burdi', 'बर्डी']}
# Police units that cover part of a district of another name
UNIT_DISTRICT = {'SRI GANGANAGAR': 'Ganganagar', 'KOTPUTALI-BAHROR': 'Kotputli-Behror', 'KHAIRTHAL-TIJARA': 'Khairthal-Tijara',
                 'SALUMBER': 'Salumbar', 'DCP CRIME': 'Jaipur', 'DCP Crime': 'Jodhpur'}
CAPITALS = {'ATS', 'SOG', 'GRP', 'DCP', 'MIDC', 'CID', 'SMS'}


def clean(text):
    return re.sub(r'\s+', ' ', re.sub('[\u200b-\u200d]', '', html.unescape(re.sub(r'<[^>]+>', '', text)))).strip()


def two_names(text):
    """'KEKRI CITY (केकडी शहर)' -> English, Hindi"""
    text = re.sub(r'^(.+?)\s*\(\1\)$', r'\1', clean(text))  # 'METRO (METRO)'
    at = re.search(r'\s*\(\s*(?=[^()]*[\u0900-\u097F])', text)
    english, hindi = (text[:at.start()], text[at.end():].rstrip(') ')) if at else (text, '')
    if hindi.count('(') > hindi.count(')'):
        hindi += ')'
    return re.sub(r'\s*-\s*', '-', re.sub(r'\s+', ' ', english)).strip(), re.sub(r'\s*-\s*', '-', hindi).strip()


def rajasthan():
    page = (SOURCES / 'rajasthan_police_stations_2025-05-24.html').read_text(encoding='utf-8')
    unit = None
    for m in re.finditer(r"<tr><th colspan='2'>(.*?)</th>|<td style='height: 24px' class ='fieldcell'>(.*?)</td>", page, re.S):
        if m[1]:
            unit = two_names(m[1])
        else:
            yield (*unit, *two_names(m[2]))


def nagpur():
    page = (SOURCES / 'nagpur_city_police_2026-12-28.html').read_text(encoding='utf-8')
    for english, marathi in dict.fromkeys(re.findall(
            r'data-en="([^"]+)" data-mr="([^"]+)"\s+data-url="[^"]+/police-station/', page)):
        yield (re.sub(r'\s*Police (Station|Thane)$', '', clean(english), flags=re.I),
               re.sub(r'\s*पोलीस (स्टेशन|ठाणे)$', '', clean(marathi)))


def nashik():
    page = (SOURCES / 'nashik_rural_police_2026-12-28.html').read_text(encoding='utf-8')
    for name in dict.fromkeys(re.findall(r'>\s*([A-Za-z. ]+?) Police Station\s*<', page)):
        yield name[0].upper() + name[1:], ''


def title(text):
    return re.sub(r"[A-Za-z]+", lambda m: m[0] if len(m[0]) < 3 or m[0] in CAPITALS else m[0].capitalize(), text) if text.isupper() else text


def build():
    data = json.loads((SOURCES / 'igod_places.json').read_text(encoding='utf-8'))
    states = {s['code']: {'name': s['name'], 'districts': {
        d['name']: {'also': ALSO.get(d['name'], []), 'towns': d['towns'], 'stations': []} for d in s['districts']}}
        for s in data['states']}

    here = states['RJ']['districts']
    for unit, unit_hindi, station, hindi in rajasthan():
        first = re.sub(r'\s+(EAST|WEST|NORTH|SOUTH|RURAL|CITY|METRO)$', '', unit)
        name = UNIT_DISTRICT.get(first) or next((d for d in here if d.upper() == first), None)
        if not name:  # railway police, ATS and Bhiwadi are units of their own
            name = title(unit)
            here.setdefault(name, {'also': [], 'towns': [], 'stations': [], 'unit_only': True})
        if first == unit and unit_hindi and unit_hindi not in here[name]['also']:
            here[name]['also'].append(unit_hindi)
        elif first != unit:
            short = re.sub(r'\s+(पूर्व|पश्चिम|उत्तर|दक्षिण|ग्रामीण|शहर|मेट्रो)$', '', unit_hindi)
            if short not in here[name]['also']:
                here[name]['also'].append(short)
        here[name]['stations'].append({'name': title(station), 'local': hindi, 'unit': title(unit)})

    mh = states['MH']['districts']
    for district, unit, found in (('Nagpur', 'Nagpur City', nagpur()), ('Nashik', 'Nashik Rural', nashik())):
        mh[district]['stations'] += [{'name': n, 'local': l, 'unit': unit, **({'also': STATION_ALSO[n]} if n in STATION_ALSO else {})}
                                    for n, l in found]
    return states


if __name__ == '__main__':
    made = build()
    (HERE / 'places.json').write_text(json.dumps(made, ensure_ascii=False), encoding='utf-8')
    count = lambda code: sum(len(d['stations']) for d in made[code]['districts'].values())
    assert count('RJ') == 1029, count('RJ')  # the total the official page itself gives
    print(len(made), 'states', sum(len(s['districts']) for s in made.values()), 'districts and units; stations: Rajasthan',
          count('RJ'), 'Maharashtra', count('MH'))
