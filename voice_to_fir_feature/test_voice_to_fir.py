"""Run: python test_voice_to_fir.py   (no speech model needed)"""
import datetime
import json
import sys
from pathlib import Path

from extractor_py import extract_fir_fields
from law_search import LAWS
from legal_db import match_statutory_sections, search_statutes
from normalizer import convert_spoken_date, normalize_intake_text
from place_match import PLACES, find_place, suggest_surnames
from router import QA_QUESTIONS
from transcriber import understand

sys.stdout.reconfigure(encoding='utf-8')


def score(cases):
    """(right act, right section, offences, wrongly suggested, no offence) - among the first five shown"""
    act = section = offences = wrong = none = 0
    for text, want in cases:
        got = match_statutory_sections(text)[:5]
        if not want:
            none, wrong = none + 1, wrong + bool(got)
            continue
        offences += 1
        name = want[0].replace('BNS', 'BNS 2023').upper()
        same_act = [g for g in got if name in g['act'].upper()]
        act += bool(same_act)
        right = any(g['section'] == want[1] for g in same_act)
        section += right
        if not right or '-v' in sys.argv:
            print('  ', text[:60], want, '->', [f"{g['act'][:25]} {g['section']}" for g in got])
    return act, section, offences, wrong, none


def test_places():
    stations = [s for d in PLACES['RJ']['districts'].values() for s in d['stations']]
    assert len(PLACES) == 36 and len(stations) == 1029

    district = lambda state, *said: find_place(list(said), 'district', state)
    for state, said, want in (
            ('MH', 'Bid', 'Beed'), ('MH', 'बीड', 'Beed'), ('MH', 'थाने', 'Thane'), ('MH', 'माझा जिल्हा नागपूर आहे', 'Nagpur'),
            ('MH', 'औरंगाबाद', 'Chhatrapati Sambhajinagar'), ('RJ', 'जयपुर', 'Jaipur'), ('RJ', 'चुरू', 'Churu'),
            ('RJ', 'श्रीगंगानगर', 'Ganganagar'), ('RJ', 'झुंझुनू', 'Jhunjhunu'), ('RJ', 'मेरा जिला सवाई माधोपुर है', 'Sawai Madhopur')):
        assert district(state, said)['value'] == want, (said, district(state, said))
    for state in ('RJ', 'MH'):
        for said in ('chori', 'चोरी', 'चुरी', 'chain', 'murder', 'गांजा', 'weed', '', 'तीन लोग आए'):
            assert not district(state, said)['value'], (said, district(state, said))
    assert district('RJ', 'किशनगढ़')['choices'] == ['Ajmer'] and district('MH', 'Navi Mumbai')['value'] == ''
    # A name read out of the hint list, with nothing like it in the sound, is not taken
    assert find_place(['Dharashiv'], 'district', 'MH', unhinted=['chain', 'Chen'])['value'] == ''

    for said, want in (('Shakardara', 'Sakkardara'), ('शकरदरा पोलीस स्टेशन', 'Sakkardara'), ('Lackadganj', 'Lakadganj'),
                       ('जरी पटका', 'Jaripatka')):
        assert find_place(said, 'station', 'MH', 'Nagpur')['value'] == want, said
    assert find_place('महिला थाना खैरथल', 'station', 'RJ', 'Khairthal-Tijara')['value'] == 'Mahila Thana Khairthal'

    box = lambda field, *said: understand(list(said), field, 'RJ', '')['value']
    assert box('phone', 'नाइन एट टू टू जीरो वन टू थ्री फोर फाइव') == '9822012345' and box('phone', '98220 1234') == ''
    assert box('uidNo', '1234 5678 9012') == '123456789012'
    # Names stay as they were said; other spellings are only offered
    assert box('complainantName', 'मनोज औगड') == 'मनोज औगड' and box('complainantName', 'माझा आयडी') == 'माझा आयडी'
    assert suggest_surnames('Sunil Deshmuk')[0] == 'Deshmukh' and 'Augad' in suggest_surnames('Manoj Ogant') and suggest_surnames('Manoj Augad') == []

    f = extract_fir_fields('माझा जिल्हा नागपूर आहे. शकरदरा पोलीस स्टेशन. काल चोरी झाली.', 'mr', 'MH')
    assert (f['district'], f['policeStation']) == ('Nagpur', 'Sakkardara')
    assert extract_fir_fields('मेरी चेन चोरी हो गई', 'hi', 'RJ')['district'] == ''


def test_whole_country():
    """The page has no State box: a place is looked for in all of India"""
    for said, want in (('नागपुर', 'Nagpur'), ('Jaipur', 'Jaipur'), ('मेरा जिला वर्धा है', 'Wardha'), ('Bilaspur (Chhattisgarh)', 'Bilaspur (Chhattisgarh)')):
        assert find_place(said, 'district')['value'] == want, (said, find_place(said, 'district'))
    assert sorted(find_place('बिलासपुर', 'district')['choices'])[:2] == ['Bilaspur (Chhattisgarh)', 'Bilaspur (Himachal Pradesh)']
    assert find_place('औरंगाबाद', 'district')['choices'][:2] == ['Aurangabad', 'Chhatrapati Sambhajinagar']
    for said in ('chori', 'चोरी', 'चुरी', 'chain', 'murder', 'गांजा', 'weed', '', 'तीन लोग आए'):
        for kind in ('district', 'station'):
            assert not find_place(said, kind)['value'], (said, kind, find_place(said, kind))

    # Sitabuldi is called Burdi by everyone in Nagpur
    for said in ('बर्डी', 'Burdi', 'सीताबर्डी', 'बर्डी पुलिस स्टेशन'):
        assert find_place(said, 'station', district='Nagpur')['value'] == 'Sitabuldi', said
        # The wrong district is chosen: offered, not filled in
        got = understand([said], 'policeStation', '', 'Jaipur')
        assert got['value'] == '' and got['choices'][-1] == 'Sitabuldi (Nagpur City)', got

    # A name the model read from the list is refused when a crime word was heard, or when another place sounds as close
    for hinted, heard in ((['Churu'], ['चोरी', 'चुरी']), (['Ujjain'], ['चीन', 'Chen']), (['Guna'], ['खून', 'कूना'])):
        assert not find_place(hinted, 'district', unhinted=heard)['value'], hinted
    got = find_place(['Wadi'], 'station', district='Nagpur', unhinted=['दी', 'बडी'])
    assert got['value'] == '' and got['choices'][:2] == ['Wadi', 'Sitabuldi'], got

    name = lambda *said: understand(list(said), 'complainantName', '', '', lang='hi')
    assert name('मेरा नाम सर्वेश देशमुख है')['value'] == 'सर्वेश देशमुख' and name('पिता का नाम रमेश वर्मा')['value'] == 'रमेश वर्मा'
    # English chosen: the Hindi model hears the name, English letters are written
    assert understand(['नितिन शर्मा'], 'complainantName', '', '', lang='en')['value'] == 'Nitin Sharma'
    assert understand(['राजेश कुमार विजय पाटिल'], 'complainantName', '', '', lang='en')['value'] == 'Rajesh Kumar Vijay Patil'
    assert name('नामदेव शिंदे')['value'] == 'नामदेव शिंदे' and not name('मेरा नाम')['sure']
    assert 'सुनीता राठौड़' in name('सुनीता', 'सुनिता रतों')['choices'], name('सुनीता', 'सुनिता रतों')

    assert understand(['लकडगं'], 'policeStation', '', 'Nagpur')['choices'].count('Lakadganj (Nagpur City)') == 0

    for said, want in (('महिला', 'Female'), ('पुरूष', 'Male'), ('मैं एक औरत हूं', 'Female'), ('female', 'Female'), ('male', 'Male'),
                       ('स्त्री', 'Female'), ('अन्य', 'Other'), ('कल रात', '')):
        assert understand([said], 'gender', '', '')['value'] == want, said
    # Hindi answers keep the Hindi spelling
    assert normalize_intake_text('सदर नागपुर', 'address', 'hi') == 'सदर नागपुर' and normalize_intake_text('सदर नागपुर', 'address', 'mr') == 'सदर नागपूर'


def test_page():
    for q in QA_QUESTIONS:
        assert q['label_hi'] and '(' in q['label'], q['id']
    assert len(QA_QUESTIONS) == 18


def test():
    assert len({s['act'] for s in LAWS}) >= 54 and len(LAWS) >= 3494

    for said, want in {
        'पन्नास हजार रुपये': '50000 रुपये', 'चौदह हजार छह सौ बत्तीस': '14632', 'दीड लाख रुपये': '150000 रुपये',
        'अडीच हजार': '2500', 'demanded dowry of 5 lakh rupees and beat me': 'demanded dowry of 500000 rupees and beat me',
        'वय 32 किंमत पन्नास हजार रुपये': 'वय 32 किंमत 50000 रुपये', 'माझा आयडी नंबर': 'माझा आयडी नंबर',
        'nine eight two two zero one two three four five': '9822012345', '98 22 01 23 45': '9822012345',
        'नाइन वन सिक्स थ्री टू फोर': '916324', 'तारीख 12/09/2026 21:00 hrs': 'तारीख 12/09/2026 21:00 hrs',
    }.items():
        assert normalize_intake_text(said) == want, (said, normalize_intake_text(said))

    now = datetime.datetime.now()
    yesterday = (now - datetime.timedelta(days=1)).strftime('%d/%m/%Y')
    assert convert_spoken_date('कल रात 10 बजे मेरी मोटरसाइकिल चोरी हो गई') == f'{yesterday} 22:00 hrs'
    assert convert_spoken_date('5 मे') == f'05/05/{now.year}'
    assert convert_spoken_date('12 डिसेंबरला') == f'12/12/{now.year}'

    f = extract_fir_fields('My name is Ravi Kumar, aged 40. Yesterday my neighbour hit me with a stick. '
                           'My phone number is 9822012345. No property was stolen.')
    assert (f['complainantName'], f['phone'], f['stolenProperties'], f['totalValue']) == ('Ravi Kumar', '9822012345', '', '')
    assert '303' not in f['actAndSections'], f['actAndSections']
    f = extract_fir_fields('माझी सोन्याची चेन हिसकावून नेली, किंमत पन्नास हजार रुपये.')
    assert (f['stolenProperties'], f['totalValue']) == ('Gold Chain', '50000'), f

    said = lambda text: [s['section'] for s in match_statutory_sections(text)]
    assert '303(2)' in said('I do not know who stole my bike') and '303(2)' not in said('चोरी झाली नाही')
    assert any('NARCOTIC' in s['act'] for s in search_statutes('गांजा', 6)) and search_statutes('304', 6)[0]['section'] == '304'

    # One complaint with several crimes must bring up all of them
    many = said('Two terrorists came, shouted at me, snatched my gold chain, raped a girl in front of me and threatened to murder me')
    assert {'304', '64(1)', '351(3)'} <= set(many) and '103(1)' not in many, many
    assert '103(1)' in said('my brother was murdered') and '103(1)' in said('He threatened us. Next day my brother was murdered')

    cases = json.loads(Path(__file__).with_name('cases_eval.json').read_text(encoding='utf-8'))
    for part in ('dev', 'held'):
        act, section, offences, wrong, none = score(cases[part])
        print(f'{part}: right act {act}/{offences}, right section {section}/{offences}, wrongly suggested {wrong}/{none}')
        assert act >= .8 * offences and not wrong


if __name__ == '__main__':
    test_places()
    test_whole_country()
    test_page()
    test()
    print('all passed')
