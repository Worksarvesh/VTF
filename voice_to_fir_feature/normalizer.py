"""
Audio text normalizer for Indian Police Voice-to-FIR system.
Handles:
1. Spoken date conversion into DD/MM/YYYY (e.g. '12 सितंबर' -> '12/09/2026', 'बारह अगस्त दो हज़ार चौबीस' -> '12/08/2024')
2. Spoken number words into numeric digits (e.g. 'चौदह हजार छह सौ बत्तीस' -> '14632', 'नाइन वन फोन सेक्स फ्री...' -> '91463...')
3. Spelling of police words (surnames are never changed here, see place_match.suggest_surnames)
4. Address and Phone separation
"""

import re
import datetime

MONTHS = {
    'जनवरी': '01', 'फ़रवरी': '02', 'फरवरी': '02', 'मार्च': '03', 'अप्रैल': '04', 'मई': '05', 'जून': '06',
    'जुलाई': '07', 'अगस्त': '08', 'सितंबर': '09', 'सितम्बर': '09', 'अक्टूबर': '10', 'अक्तूबर': '10',
    'नवंबर': '11', 'नवम्बर': '11', 'दिसंबर': '12', 'दिसम्बर': '12',
    'जानेवारी': '01', 'फेब्रुवारी': '02', 'एप्रिल': '04', 'मे': '05',
    'जुलै': '07', 'ऑगस्ट': '08', 'सप्टेंबर': '09', 'ऑक्टोबर': '10', 'नोव्हेंबर': '11', 'डिसेंबर': '12',
    'january': '01', 'february': '02', 'march': '03', 'april': '04', 'may': '05', 'june': '06',
    'july': '07', 'august': '08', 'september': '09', 'october': '10', 'november': '11', 'december': '12'
}

WORD_TO_NUM = [
    ('इकतीस', '31'), ('एकतीस', '31'), ('तीस', '30'), ('उनतीस', '29'), ('एकोणतीस', '29'),
    ('अट्ठाईस', '28'), ('अठ्ठावीस', '28'), ('सत्ताईस', '27'), ('सत्तावीस', '27'), ('छब्बीस', '26'),
    ('सव्वीस', '26'), ('पच्चीस', '25'), ('पंचवीस', '25'), ('चौबीस', '24'), ('चोवीस', '24'),
    ('तेईस', '23'), ('तेवीस', '23'), ('बाईस', '22'), ('बावीस', '22'), ('इक्कीस', '21'),
    ('एकवीस', '21'), ('बीस', '20'), ('वीस', '20'), ('उन्नीस', '19'), ('एकोणीस', '19'),
    ('अठारह', '18'), ('अठरा', '18'), ('सत्रह', '17'), ('सतरा', '17'), ('सोलह', '16'),
    ('सोळा', '16'), ('पंद्रह', '15'), ('पंधरा', '15'), ('चौदह', '14'), ('चौदा', '14'),
    ('तेरह', '13'), ('तेरा', '13'), ('बारह', '12'), ('बारा', '12'), ('ग्यारह', '11'),
    ('अकरा', '11'), ('दस', '10'), ('दहा', '10'), ('नौ', '09'), ('नऊ', '09'),
    ('आठ', '08'), ('सात', '07'), ('छह', '06'), ('सहा', '06'), ('पांच', '05'),
    ('पाच', '05'), ('चार', '04'), ('तीन', '03'), ('दो', '02'), ('दोन', '02'), ('एक', '01')
]

HINDI_NUMS = {
    'शून्य': 0, 'ज़ीरो': 0, 'जीरो': 0, 'झिरो': 0, 'zero': 0,
    'एक': 1, 'वन': 1, 'one': 1,
    'दो': 2, 'दोन': 2, 'टू': 2, 'two': 2,
    'तीन': 3, 'थ्री': 3, 'फ्री': 3, 'three': 3,
    'चार': 4, 'फोर': 4, 'four': 4,
    'पांच': 5, 'पाच': 5, 'फाइव': 5, 'five': 5,
    'छह': 6, 'सहा': 6, 'सिक्स': 6, 'सेक्स': 6, 'six': 6,
    'सात': 7, 'सेवन': 7, 'seven': 7,
    'आठ': 8, 'एट': 8, 'eight': 8,
    'नौ': 9, 'नऊ': 9, 'नाइन': 9, 'nine': 9,
    'दस': 10, 'दहा': 10, 'टेन': 10, 'ten': 10,
    'ग्यारह': 11, 'अकरा': 11,
    'बारह': 12, 'बारा': 12,
    'तेरह': 13, 'तेरा': 13,
    'चौदह': 14, 'चौदा': 14,
    'पंद्रह': 15, 'पंधरा': 15,
    'सोलह': 16, 'सोळा': 16,
    'सत्रह': 17, 'सतरा': 17,
    'अठारह': 18, 'अठरा': 18,
    'उन्नीस': 19, 'एकोणीस': 19,
    'बीस': 20, 'वीस': 20,
    'इक्कीस': 21, 'एकवीस': 21,
    'बाईस': 22, 'बावीस': 22,
    'तेईस': 23, 'तेवीस': 23,
    'चौबीस': 24, 'चोवीस': 24,
    'पच्चीस': 25, 'पंचवीस': 25,
    'छब्बीस': 26, 'सव्वीस': 26,
    'सत्ताईस': 27, 'सत्तावीस': 27,
    'अट्ठाईस': 28, 'अठ्ठावीस': 28,
    'उनतीस': 29, 'एकोणतीस': 29,
    'तीस': 30,
    'इकतीस': 31, 'एकतीस': 31,
    'बत्तीस': 32, 'तैंतीस': 33, 'चौंतीस': 34, 'पैंतीस': 35,
    'छत्तीस': 36, 'सैंतीस': 37, 'अड़तीस': 38, 'उनतालीस': 39,
    'चालीस': 40, 'चाळीस': 40,
    'पचास': 50, 'पन्नास': 50,
    'साठ': 60, 'सत्तर': 70, 'अस्सी': 80, 'ऐंशी': 80,
    'नब्बे': 90, 'नव्वद': 90
}

PHONETIC_CORRECTIONS = [
    # Police words commonly misheard by ASR
    (r'(?:शिवाजीनगर|शिवाजी\s+नगर)', 'शिवाजी नगर'),
    (r'(?:सदरथाना|सदरथाने)', 'सदर पोलीस स्टेशन'),
    (r'(?:सीताबर्डी|सीताबुलदी)', 'सीताबर्डी'),
    (r'(?:धरमपेठ|धर्मपेठ)', 'धरमपेठ'),
    (r'(?:तक्रार\s*दार)', 'तक्रारदार'),
    (r'(?:मुद्दे\s*माल)', 'मुद्देमाल'),
    (r'(?:पंच\s*नामा)', 'पंचनामा'),
    (r'(?:एफआईआर|एफ\s*आई\s*आर|एफआयआर|एफ\s*आय\s*आर)', 'FIR'),
]

def correct_phonetics(text: str, lang: str = "mr") -> str:
    """Correct commonly misrecognized police terminology."""
    out = text
    for pattern, repl in PHONETIC_CORRECTIONS:
        out = re.sub(pattern, repl, out, flags=re.IGNORECASE)
    if lang == 'mr':
        out = out.replace('नागपुर', 'नागपूर')  # the Marathi spelling; in Hindi नागपुर is right
    return out

def extract_spoken_time(text: str) -> str:
    """
    Extracts time of day from Indian language expressions in Marathi, Hindi, and English.
    Handles:
      - सकाळी (sakali) / सकाळचे / पहाटे / सुबह / सवेरे / morning / am -> AM (00:00 - 11:59)
      - दुपारी (dupari) / दुपारचे / दोपहर / afternoon -> PM (12:00 - 16:59)
      - संध्याकाळी (sandhyakali) / सायंकाळी / शाम / evening -> PM (17:00 - 20:59)
      - रात्री (ratri) / रात / night / pm -> PM / 24-hr (21:00 - 23:59)
      - Fractional expressions: साडे (half past), सव्वा (quarter past), पावणे (quarter to), दीड (1:30), अडीच (2:30)
      - 24-hr military/police format conversion (HH:MM hrs)
    """
    if not text:
        return ""

    raw = text.strip()
    for idx, char in enumerate('०१२३४५६७८९'):
        raw = raw.replace(char, str(idx))

    w_map = {w: int(n) for w, n in WORD_TO_NUM}
    w_map.update(HINDI_NUMS)

    is_morning = bool(re.search(r'(सकाळी|सकाळ|पहाटे|सुबह|सवेरे|भोर|प्रातः|morning|\bam\b|subah|sakali|savere|pahate)', raw, re.I))
    is_afternoon = bool(re.search(r'(दुपारी|दुपार|दोपहर|afternoon|dupari|dopahar)', raw, re.I))
    is_evening = bool(re.search(r'(संध्याकाळी|संध्याकाळ|सायंकाळी|सायंकाळ|सांजेला|शाम|सांझ|evening|shaam|sandhyakali|sayankali)', raw, re.I))
    is_night = bool(re.search(r'(रात्री|रात्र|रात|night|raat|ratri)', raw, re.I))
    is_pm = bool(re.search(r'(\bpm\b|p\.m\.)', raw, re.I))
    is_am = bool(re.search(r'(\bam\b|a\.m\.)', raw, re.I))

    hour = None
    minute = 0

    # Special Indian words: दीड (1:30), अडीच (2:30)
    if re.search(r'(दीड|डेढ़|dedh|deed)', raw, re.I):
        hour = 1
        minute = 30
    elif re.search(r'(अडीच|ढाई|dhai|adeech)', raw, re.I):
        hour = 2
        minute = 30

    # Check साडे (half past), सव्वा (quarter past), पावणे (quarter to)
    half_match = re.search(r'(?:साडे|साढ़े|sade)\s*(\d{1,2}|[^\s]+)', raw, re.I)
    if half_match and hour is None:
        h_token = half_match.group(1)
        h_val = int(h_token) if h_token.isdigit() else w_map.get(h_token)
        if h_val:
            hour = h_val
            minute = 30

    quarter_match = re.search(r'(?:सव्वा|सवा|sawwa|sawa)\s*(\d{1,2}|[^\s]+)', raw, re.I)
    if quarter_match and hour is None:
        h_token = quarter_match.group(1)
        h_val = int(h_token) if h_token.isdigit() else w_map.get(h_token)
        if h_val:
            hour = h_val
            minute = 15

    pawne_match = re.search(r'(?:पावणे|पौने|pawne|paune)\s*(\d{1,2}|[^\s]+)', raw, re.I)
    if pawne_match and hour is None:
        h_token = pawne_match.group(1)
        h_val = int(h_token) if h_token.isdigit() else w_map.get(h_token)
        if h_val:
            hour = (h_val - 1) if h_val > 1 else 12
            minute = 45

    # Check HH:MM or HH.MM (e.g. 09:30, 14:00, 9.30)
    hhmm_match = re.search(r'\b(\d{1,2})[:.](\d{2})\b', raw)
    if hhmm_match and hour is None:
        hour = int(hhmm_match.group(1))
        minute = int(hhmm_match.group(2))

    # Check X वाजून Y मिनिटे / X बजकर Y मिनट
    min_word_match = re.search(r'(\d{1,2})\s*(?:वाजता|बजे|वाजुन|वाजवून|वाजून|बजकर)?\s*(\d{1,2})\s*(?:मिनिटे|मिनिटांनी|मिनिट|मिनट|minute|minutes|mins)', raw)
    if min_word_match and hour is None:
        hour = int(min_word_match.group(1))
        minute = int(min_word_match.group(2))

    # Standard hour with वाजता / बजे / hrs / hours
    if hour is None:
        h_match = re.search(r'(\d{1,2})\s*(?:वाजता|बजे|hrs|hours)', raw, re.I)
        if h_match:
            hour = int(h_match.group(1))

    # Isolated digits accompanied by period keyword (e.g. "सकाळी 9", "दोपहर 2", "subah 8")
    if hour is None:
        iso_match = (
            re.search(r'(?:सकाळी|सुबह|दुपारी|दोपहर|संध्याकाळी|सायंकाळी|शाम|रात्री|रात|morning|evening|night|afternoon|subah|shaam|sakali|dupari|raat)\s*(\d{1,2})\b', raw, re.I)
            or re.search(r'\b(\d{1,2})\s*(?:सकाळी|सुबह|दुपारी|दोपहर|संध्याकाळी|सायंकाळी|शाम|रात्री|रात|morning|evening|night|afternoon|subah|shaam|sakali|dupari|raat|am|pm)\b', raw, re.I)
        )
        if iso_match:
            hour = int(iso_match.group(1))

    # Number words followed by वाजता / बजे
    if hour is None:
        for w, v in w_map.items():
            if re.search(rf'{re.escape(w)}\s*(?:वाजता|बजे)', raw):
                hour = v
                break

    if hour is None:
        return ""

    # 12-hr to 24-hr police/military conversion
    if is_morning or is_am:
        if hour == 12:
            hour = 0
    elif is_afternoon:
        if hour < 12:
            hour += 12
    elif is_evening:
        if hour < 12:
            hour += 12
    elif is_night:
        if 6 <= hour <= 11:
            hour += 12
        elif hour == 12:
            hour = 0
    elif is_pm:
        if hour < 12:
            hour += 12

    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return ""

    return f"{hour:02d}:{minute:02d} hrs"

def convert_spoken_date(text: str) -> str:
    """
    Converts spoken date expressions into standard DD/MM/YYYY format with optional time.
    E.g.:
      - '12 सितंबर' -> '12/09/2026'
      - '12 सितंबर काल रात्री ९ वाजता' -> '12/09/2026 21:00 hrs'
      - 'काल रात्री ९ वाजता' -> '10/09/2026 21:00 hrs'
    """
    raw = text.strip()
    if not raw:
        return ""

    now = datetime.datetime.now()

    # Normalize Devanagari numerals
    for idx, char in enumerate('०१२३४५६७८९'):
        raw = raw.replace(char, str(idx))

    time_part = extract_spoken_time(raw)

    # 1. Check explicit Month name FIRST (so '12 सितंबर काल रात्री' matches 12 सितंबर, NOT yesterday)
    matched_month = None
    m_span = None
    for m_k, m_v in MONTHS.items():
        # A whole word for short names: 'मेरी' is not 'मे'. Longer ones may have an ending (डिसेंबरला)
        end = r'(?![A-Za-z\u0900-\u097F])' if len(m_k) <= 3 else ''
        m_search = re.search(r'(?<![A-Za-z\u0900-\u097F])' + re.escape(m_k) + end, raw, re.IGNORECASE)
        if m_search and m_k == 'may' and not re.search(r'\d\w*\s*$', raw[:m_search.start()]) \
                and not re.match(r'\s*\d', raw[m_search.end():]):
            continue  # 'he may come'
        if m_search:
            matched_month = m_v
            m_span = m_search.span()
            break

    if matched_month:
        before_month = raw[:m_span[0]].strip()
        after_month = raw[m_span[1]:].strip()

        # Day parsing
        day_str = '01'
        d_m = re.search(r'(\d{1,2})', before_month)
        if d_m:
            day_str = f"{int(d_m.group(1)):02d}"
        else:
            found_day = False
            for w_k, w_v in WORD_TO_NUM:
                if w_k in before_month:
                    day_str = w_v
                    found_day = True
                    break
            if not found_day:
                d_after = re.search(r'^\s*(\d{1,2})\b', after_month)
                if d_after:
                    day_str = f"{int(d_after.group(1)):02d}"

        # Year parsing
        year_str = str(now.year)
        y_m = re.search(r'\b(20\d{2})\b', after_month) or re.search(r'\b(20\d{2})\b', before_month)
        if y_m:
            year_str = y_m.group(1)
        else:
            year_words = [
                ('चौबीस', '2024'), ('चोवीस', '2024'),
                ('पच्चीस', '2025'), ('पंचवीस', '2025'),
                ('छब्बीस', '2026'), ('सव्वीस', '2026'),
                ('तेईस', '2023'), ('तेवीस', '2023')
            ]
            for yw, yv in year_words:
                if yw in after_month or yw in before_month:
                    year_str = yv
                    break

        date_res = f"{day_str}/{matched_month}/{year_str}"
        return f"{date_res} {time_part}".strip() if time_part else date_res

    # 2. Existing numeric format DD/MM/YYYY or DD-MM-YYYY
    dm_already = re.search(r'\b(\d{1,2})[\/\-\.](\d{1,2})[\/\-\.](\d{2,4})\b', raw)
    if dm_already:
        d, m, y = dm_already.groups()
        if len(y) == 2:
            y = "20" + y
        date_res = f"{int(d):02d}/{int(m):02d}/{y}"
        return f"{date_res} {time_part}".strip() if time_part else date_res

    # 3. Relative date fallback ('today' / 'yesterday' / 'आज' / 'काल')
    if re.search(r'\b(today|आज)\b', raw, re.IGNORECASE):
        date_res = now.strftime("%d/%m/%Y")
        return f"{date_res} {time_part}".strip() if time_part else date_res
    if re.search(r'\b(yesterday|काल|कल)\b', raw, re.IGNORECASE):
        date_res = (now - datetime.timedelta(days=1)).strftime("%d/%m/%Y")
        return f"{date_res} {time_part}".strip() if time_part else date_res

    if time_part:
        return time_part

    return raw

def convert_spoken_numbers(text: str) -> str:
    """
    Converts compound and single spoken number words into clean numeric digits.
    E.g.
      - 'चौदह हजार छह सौ बत्तीस' -> '14632'
      - 'पन्नास हजार रुपये' -> '50000 रुपये'
      - 'नाइन वन सिक्स थ्री टू फोर' -> '916324'
    """
    raw = text.strip()
    if not raw:
        return ""

    for idx, char in enumerate('०१२३४५६७८९'):
        raw = raw.replace(char, str(idx))

    # Amounts such as 'चौदह हजार छह सौ बत्तीस': only number words standing together are added up
    units = {'सौ': 100, 'शे': 100, 'hundred': 100, 'शंभर': 100, 'हजार': 1000, 'हज़ार': 1000, 'thousand': 1000,
             'लाख': 100000, 'lakh': 100000, 'lakhs': 100000, 'कोटी': 10000000, 'करोड़': 10000000, 'crore': 10000000}
    parts = {'दीड': 1.5, 'डेढ़': 1.5, 'अडीच': 2.5, 'ढाई': 2.5}

    def value(word):
        word = re.sub(r'[,।.]', '', word).lower()
        return int(word) if word.isdecimal() else parts.get(word, HINDI_NUMS.get(word))

    def add_up(run):
        total = current = 0
        for word in run:
            unit = units.get(re.sub(r'[,।.]', '', word).lower())
            if unit is None:
                current += value(word)
            elif unit == 100:
                current = (current or 1) * 100
            else:
                total, current = total + (current or 1) * unit, 0
        ending = re.search(r'[,।.]*$', run[-1]).group()
        return f'{int(total + current)}{ending}'

    out, run = [], []
    for word in raw.split() + [None]:
        clean = re.sub(r'[,।.]', '', word or '').lower()
        if word and (clean in units or value(word) is not None):
            run.append(word)
            if word[-1] not in ',।.':
                continue
            word = ''
        if run:
            has_unit = any(re.sub(r'[,।.]', '', w).lower() in units for w in run)
            out += [add_up(run)] if has_unit else run
            run = []
        if word:
            out.append(word)
    raw = ' '.join(out)

    # Word-by-word single digit replacement
    words = raw.split()
    new_words = []

    for w in words:
        clean_w = re.sub(r'[,।\.]', '', w)
        if clean_w in ('सेक्स', 'फ्री') and not (new_words and new_words[-1].isdigit()):
            new_words.append(w)  # a digit only inside a spoken number
        elif clean_w in HINDI_NUMS:
            new_words.append(str(HINDI_NUMS[clean_w]) + w[len(w.rstrip(',।.')):])
        elif clean_w.lower() == 'फोन' and len(new_words) > 0 and new_words[-1].isdigit():
            new_words.append('4')
        else:
            new_words.append(w)

    result = ' '.join(new_words)

    # Combine adjacent single digits e.g. "9 1 6 3 2 4" -> "916324"
    # and a phone number said in groups, but not an age next to an amount
    def join(m):
        groups = m.group().split()
        whole = ''.join(groups)
        return whole if len(whole) in (10, 12) or all(len(g) == 1 for g in groups) else m.group()

    result = re.sub(r'(?<![\d/:.])\d+(?:\s+\d+)+(?![\d/:.]\d)', join, result)

    return result

def normalize_intake_text(text: str, target_field: str = "", lang: str = "mr") -> str:
    """
    Master normalizer applied to user's spoken answer.
    """
    if not text:
        return ""

    out = correct_phonetics(text, lang)

    if target_field in ['dateOfOccurrence', 'firDate', 'occurrenceDateTime', 'firDateTime', 'infoReceivedTime']:
        converted_date = convert_spoken_date(out)
        if converted_date != out:
            return converted_date

    if target_field in ['timeOfOccurrence', 'time', 'firTime']:
        t = extract_spoken_time(out)
        if t:
            return t

    out = convert_spoken_numbers(out)

    return out.strip()
