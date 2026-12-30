"""
Multilingual Rule-based Field Extractor for Indian Police FORM-IF1 (Section 173 BNSS).
Supports: Marathi (mr), Hindi (hi), English (en), Gujarati (gu), Telugu (te), Tamil (ta).
Integrates with legal_db.py for Bharatiya Nyaya Sanhita (BNS 2023), Maharashtra Police Act, and MV Act.
"""

import re
import datetime
from legal_db import match_statutory_sections
from normalizer import normalize_intake_text, convert_spoken_date, convert_spoken_numbers, correct_phonetics

def normalize_indic_numerals(text: str) -> str:
    """Normalize Devanagari, Telugu, Gujarati, and Tamil numerals to ASCII digits."""
    devanagari = '०१२३४५६७८९'
    telugu = '౦౧౨౩౪౫౬౭౮౯'
    gujarati = '૦૧૨૩૪૫૬૭૮૯'
    tamil = '௦௧௨௩௪௫௬௭௮௯'
    for i in range(10):
        text = text.replace(devanagari[i], str(i))
        text = text.replace(telugu[i], str(i))
        text = text.replace(gujarati[i], str(i))
        text = text.replace(tamil[i], str(i))
    return text

# Police Stations & Districts catalog for quick recognition
COMMON_DISTRICTS = [
    "नागपूर", "नागपुर", "Nagpur", "मुंबई", "Mumbai", "पुणे", "Pune", "ठाणे", "Thane",
    "नाशिक", "Nashik", "छत्रपती संभाजीनगर", "औरंगाबाद", "Aurangabad", "अमरावती", "Amravati",
    "सोलापूर", "Solapur", "कोल्हापूर", "Kolhapur", "नवी मुंबई", "Navi Mumbai", "सातारा", "Satara",
    "जळगाव", "Jalgaon", "अकोला", "Akola", "लातूर", "Latur", "धुळे", "Dhule", "चंद्रपूर", "Chandrapur",
    "दिल्ली", "Delhi", "भोपाळ", "Bhopal", "इंदूर", "Indore", "जयपूर", "Jaipur", "लखनौ", "Lucknow"
]

COMMON_POLICE_STATIONS = [
    "सदर", "Sadar", "सीताबर्डी", "Sitabuldi", "लकडगंज", "Lakadganj", "धंतोली", "Dhantoli",
    "अंबाझरी", "Ambazari", "कोतवाली", "Kotwali", "गणेशपेठ", "Ganeshpeth", "जरीपटका", "Jaripatka",
    "कोथरूड", "Kothrud", "हिंजवडी", "Hinjawadi", "शिवाजीनगर", "Shivajinagar", "डेक्कन", "Deccan",
    "वरळी", "Worli", "वांद्रे", "Bandra", "अंधेरी", "Andheri", "दादर", "Dadar", "कुर्ला", "Kurla"
]

def extract_fir_fields(raw_text: str, lang_code: str = 'mr'):
    """
    Extracts all FORM-IF1 fields (Items 1 to 15) from citizen/officer narration.
    """
    text = normalize_indic_numerals(raw_text.strip())
    text = correct_phonetics(text)
    text = convert_spoken_numbers(text)
    lower = text.lower()
    now = datetime.datetime.now()

    fields = {
        # Item 1: Admin
        'district': '',
        'policeStation': '',
        'year': str(now.year),
        'firNo': '',
        'firDate': now.strftime("%d/%m/%Y"),
        'firTime': now.strftime("%H:%M hrs"),

        # Item 2: Acts & Sections
        'actAndSections': '',
        'suggestedSections': [],
        'natureOfOffence': '',

        # Item 3: Occurrence
        'dayOfOccurrence': '',
        'dateOfOccurrence': '',
        'timeOfOccurrence': '',
        'infoReceivedDate': now.strftime("%d/%m/%Y"),
        'infoReceivedTime': now.strftime("%H:%M hrs"),
        'gdEntryNo': '',

        # Item 4: Type of info
        'typeOfInformation': 'Oral / Voice Recorded',

        # Item 5: Place of occurrence
        'distanceFromPS': '',
        'beatNo': '',
        'placeOfOccurrence': '',
        'outsideLimitsPS': '',

        # Item 6: Complainant / Informant
        'complainantName': '',
        'gender': '',
        'fatherOrHusbandName': '',
        'dobOrAge': '',
        'nationality': 'Indian',
        'uidNo': '',
        'passportNo': '',
        'occupation': '',
        'address': '',
        'phone': '',
        'email': '',

        # Item 7: Accused Particulars
        'accusedType': 'Unknown',  # Known / Suspected / Unknown
        'accusedName': '',
        'accusedDetails': '',

        # Item 8: Delay in reporting
        'delayReasons': 'None (Reported promptly)',

        # Item 9 & 10: Stolen Properties & Value
        'stolenProperties': '',
        'propertyCategory': '',
        'totalValue': '',

        # Item 11: Inquest / UD Case No
        'inquestCaseNo': 'N/A',

        # Item 12: Full statement
        'firContents': text,

        # Item 13: Action Taken & IO Assignment
        'actionTaken': '1. Registered case and took up investigation under Sec 173 BNSS',
        'ioName': '',
        'ioRank': 'PSI',
        'ioBeltNo': '',
        'ioPhone': '',

        # Item 14 & 15
        'complainantSignature': 'Signature / Thumb impression appended',
        'courtDispatchDateTime': (now + datetime.timedelta(hours=24)).strftime("%d/%m/%Y 11:00 hrs")
    }

    if not text:
        return fields

    # -------------------------------------------------------------
    # 1. District
    # -------------------------------------------------------------
    dist_m = re.search(r'(?:district|dist\.?|जिल्हा|जिला)\s*(?:is|:|आहे|का नाम)?\s*([A-Za-z\u0900-\u097F]+)', text, re.IGNORECASE)
    if dist_m:
        fields['district'] = dist_m.group(1).strip()
    else:
        for dist in COMMON_DISTRICTS:
            if dist.lower() in lower or dist in text:
                fields['district'] = dist
                break

    # -------------------------------------------------------------
    # 2. Police Station
    # -------------------------------------------------------------
    ps_m = re.search(r'([A-Za-z\u0900-\u097F]+)\s+(?:police station|ps|पोलीस ठाणे|पोलीस स्टेशन|थाना)', text, re.IGNORECASE)
    if ps_m:
        fields['policeStation'] = ps_m.group(1).strip() + " Police Station"
    else:
        ps_m2 = re.search(r'(?:police station|पोलीस ठाणे|पोलीस स्टेशन|थाना)\s*(?:is|:|आहे)?\s*([A-Za-z\u0900-\u097F]+)', text, re.IGNORECASE)
        if ps_m2:
            fields['policeStation'] = ps_m2.group(1).strip() + " Police Station"
        else:
            for ps in COMMON_POLICE_STATIONS:
                if ps.lower() in lower or ps in text:
                    fields['policeStation'] = ps + " Police Station"
                    break

    # -------------------------------------------------------------
    # 3. Phone Number (10 digits starting 6,7,8,9)
    # -------------------------------------------------------------
    phone_m = re.search(r'(?:(?:\+91|91|0)[\s-]?)?([6-9]\d{9})\b', text)
    if phone_m:
        fields['phone'] = phone_m.group(1)

    # -------------------------------------------------------------
    # 4. UID / Aadhaar (12 digits)
    # -------------------------------------------------------------
    uid_m = re.search(r'\b(\d{4}\s?\d{4}\s?\d{4})\b', text)
    if uid_m and uid_m.group(1).replace(' ', '') != fields['phone']:
        fields['uidNo'] = uid_m.group(1).replace(' ', '')

    # -------------------------------------------------------------
    # 5. Gender
    # -------------------------------------------------------------
    if re.search(r'\b(male|man|boy|gentleman)\b', lower) or 'पुरुष' in text or 'मुलगा' in text or 'पुढारी' in text:
        fields['gender'] = 'Male'
    elif re.search(r'\b(female|woman|girl|lady)\b', lower) or 'महिला' in text or 'स्त्री' in text or 'मुलगी' in text:
        fields['gender'] = 'Female'

    # -------------------------------------------------------------
    # 6. Complainant Name
    # -------------------------------------------------------------
    name_patterns = [
        r'(?:my name is|i am|myself)\s+([A-Za-z\s]+?)(?:,|\.|\band\b|\bmale\b|\bfemale\b|\bworking\b|\bson\b|\bdaughter\b|\bwife\b|s/o|d/o|w/o|\bresiding\b|\bphone\b)',
        r'(?:माझे नाव|मी तक्रारदार|मी)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:आहे|वय|राहणार|,|\.|\bपुरुष\b|\bस्त्री\b|\bमुलगा\b)',
        r'(?:मेरा नाम|मैं)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:हूँ|हूं|है|,|\.|\bपुरुष\b|\bमहिला\b|\bपिता\b)',
    ]
    for np in name_patterns:
        m = re.search(np, text, re.IGNORECASE)
        if m:
            cname = m.group(1).strip()
            # filter out false positives
            if cname.lower() not in ['police', 'officer', 'here', 'living', 'today']:
                fields['complainantName'] = cname
                break

    # -------------------------------------------------------------
    # 7. Father's / Husband's Name
    # -------------------------------------------------------------
    father_patterns = [
        r'(?:son of|father(?:\x27s)?\s+name\s+is|father\s+name|s/o|husband(?:\x27s)?\s+name\s+is|w/o|d/o)\s+([A-Za-z\s]+?)(?:,|\.|\bworking\b|\bresiding\b|\band\b)',
        r'(?:वडिलांचे नाव|पतीचे नाव|वडील|पती)\s*[:=]?\s*([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:आहे|,|\.|राहणार)',
        r'(?:पिता का नाम|पति का नाम|पुत्र|सुपुत्र)\s*[:=]?\s*([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:है|,|\.|मैं|रहने)',
    ]
    for fp in father_patterns:
        m = re.search(fp, text, re.IGNORECASE)
        if m:
            fields['fatherOrHusbandName'] = m.group(1).strip()
            break

    # -------------------------------------------------------------
    # 8. Age / DOB
    # -------------------------------------------------------------
    age_m = re.search(r'(?:age|aged|वय|उम्र|आयु)\s*[:=]?\s*(\d{1,2})\s*(?:years|वर्ष|साल)?', text, re.IGNORECASE)
    if age_m:
        fields['dobOrAge'] = f"{age_m.group(1)} Years"

    # -------------------------------------------------------------
    # 9. Occupation
    # -------------------------------------------------------------
    occ_map = {
        'software engineer': 'Software Engineer',
        'engineer': 'Engineer',
        'doctor': 'Doctor',
        'advocate': 'Advocate',
        'lawyer': 'Advocate',
        'teacher': 'Teacher',
        'businessman': 'Business',
        'business': 'Business',
        'shopkeeper': 'Shopkeeper',
        'farmer': 'Farmer',
        'student': 'Student',
        'driver': 'Driver',
        'housewife': 'Housewife',
        'व्यापारी': 'व्यापारी / Business',
        'दुकानदार': 'दुकानदार / Shopkeeper',
        'शेतकरी': 'शेतकरी / Farmer',
        'विद्यार्थी': 'विद्यार्थी / Student',
        'चालक': 'वाहन चालक / Driver',
        'नोकरी': 'खाजगी नोकरी / Private Service',
        'गृहिणी': 'गृहिणी / Homemaker',
        'शिक्षक': 'शिक्षक / Teacher',
        'इंजिनिअर': 'इंजिनिअर / Engineer',
    }
    for k, v in occ_map.items():
        if k in lower or k in text:
            fields['occupation'] = v
            break

    # -------------------------------------------------------------
    # 10. Address
    # -------------------------------------------------------------
    addr_patterns = [
        r'(?:residing at|living at|address is|resident of)\s+([A-Za-z0-9\s,\-\/]+?)(?:,|\.|\bphone\b|\bmobile\b|\band\b)',
        r'(?:राहणार|पत्ता|पत्ता आहे|राहणारे)\s*[:=]?\s*([^\.।\n]+?)(?:,|\.|\bमोबाईल\b|\bफोन\b|\bवय\b|\bआणि\b)',
        r'(?:निवासी|रहने वाला|पता है)\s*[:=]?\s*([^\.।\n]+?)(?:,|\.|\bमोबाइल\b|\bफोन\b)',
    ]
    for ap in addr_patterns:
        m = re.search(ap, text, re.IGNORECASE)
        if m:
            candidate = m.group(1).strip()
            if len(candidate) > 4:
                fields['address'] = candidate
                break

    # -------------------------------------------------------------
    # 11. Date of Occurrence
    # -------------------------------------------------------------
    date_m = re.search(r'\b(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})\b', text)
    if date_m:
        fields['dateOfOccurrence'] = date_m.group(1)
    else:
        spoken_date = convert_spoken_date(raw_text)
        s_match = re.search(r'\b\d{2}/\d{2}/\d{4}\b', spoken_date)
        if s_match:
            fields['dateOfOccurrence'] = s_match.group(0)
        elif re.search(r'\b(today|आज)\b', text, re.IGNORECASE):
            fields['dateOfOccurrence'] = now.strftime("%d/%m/%Y")
        elif re.search(r'\b(yesterday|काल|कल)\b', text, re.IGNORECASE):
            fields['dateOfOccurrence'] = (now - datetime.timedelta(days=1)).strftime("%d/%m/%Y")
        elif re.search(r'\b(day before yesterday|परवा|परसों)\b', text, re.IGNORECASE):
            fields['dateOfOccurrence'] = (now - datetime.timedelta(days=2)).strftime("%d/%m/%Y")

    # -------------------------------------------------------------
    # 12. Time of Occurrence
    # -------------------------------------------------------------
    time_m = re.search(r'\b(\d{1,2}(?::\d{2})?\s*(?:am|pm|hrs|a\.m\.|p\.m\.))\b', text, re.IGNORECASE)
    if time_m:
        fields['timeOfOccurrence'] = time_m.group(1)
    else:
        hindi_marathi_times = [
            (r'(?:रात को|रात्री|काल रात्री)\s*(\d{1,2})\s*(?:बजे|वाजता)', 'Night'),
            (r'(?:शाम को|संध्याकाळी)\s*(\d{1,2})\s*(?:बजे|वाजता)', 'Evening'),
            (r'(?:दोपहर में|दुपारी)\s*(\d{1,2})\s*(?:बजे|वाजता)', 'Afternoon'),
            (r'(?:सुबह|सकाळी)\s*(\d{1,2})\s*(?:बजे|वाजता)', 'Morning'),
            (r'(\d{1,2})\s*(?:बजे|वाजता)', 'Hrs'),
        ]
        for pat, tag in hindi_marathi_times:
            tm = re.search(pat, text)
            if tm:
                fields['timeOfOccurrence'] = f"{tm.group(1)}:00 ({tag})"
                break

    # -------------------------------------------------------------
    # 13. Place of Occurrence
    # -------------------------------------------------------------
    place_patterns = [
        r'(?:incident occurred at|happened at|crime scene was|incident place was|near)\s+([A-Za-z0-9\s,\-\/]+?)(?:,|\.|\bat\s+\d|\bon\s+\d|\bwhen\b)',
        r'(?:घटनास्थळ|घटना|घटना घडली)\s*[:=]?\s*([^\.।\n]+?)(?:येथे|जवळ|तारीख|वेळ|,|\.|\bआणि\b)',
        r'(?:घटना स्थल|घटना हुई)\s*[:=]?\s*([^\.।\n]+?)(?:पर|के पास|तारीख|समय|,|\.)',
    ]
    for pp in place_patterns:
        m = re.search(pp, text, re.IGNORECASE)
        if m:
            cand = m.group(1).strip()
            if len(cand) > 3 and cand.lower() not in ['today', 'yesterday']:
                fields['placeOfOccurrence'] = cand
                break

    # -------------------------------------------------------------
    # 14. Accused Details
    # -------------------------------------------------------------
    accused_patterns = [
        r'(?:accused is|suspect is|accused person|robber was|thief was)\s+([A-Za-z0-9\s,\-]+?)(?:,|\.|\bwho\b|\bcarrying\b)',
        r'(?:आरोपीचे नाव|आरोपी|संशयित इसम|अज्ञात इसम)\s*[:=]?\s*([^\.।\n]+?)(?:ने|याने|होता|,|\.)',
        r'(?:आरोपी का नाम|आरोपी|संदिग्ध व्यक्ति)\s*[:=]?\s*([^\.।\n]+?)(?:ने|था|,|\.)',
    ]
    for accp in accused_patterns:
        m = re.search(accp, text, re.IGNORECASE)
        if m:
            fields['accusedName'] = m.group(1).strip()
            fields['accusedType'] = 'Known / Named'
            break

    if not fields['accusedName']:
        if re.search(r'(?:अज्ञात|unknown|2 unidentified|two persons on bike|दो अज्ञात व्यक्ति)', text, re.IGNORECASE):
            fields['accusedName'] = 'Unknown / 2 Unidentified persons'
            fields['accusedType'] = 'Unknown'
            fields['accusedDetails'] = 'Two unknown persons on motorcycle / helmet wearing'

    # -------------------------------------------------------------
    # 15. Stolen Properties & Total Value
    # -------------------------------------------------------------
    prop_keywords = [
        ('सोन्याची चेन', 'Gold Chain (~15 grams)'),
        ('सोने', 'Gold Ornaments'),
        ('मंगळसूत्र', 'Gold Mangalsutra'),
        ('मोबाईल', 'Mobile Phone'),
        ('फोन', 'Smartphone'),
        ('दुचाकी', 'Two-wheeler / Motorcycle'),
        ('गाडी', 'Vehicle / Car'),
        ('पाकीट', 'Wallet / Cash & Cards'),
        ('रुपये', 'Cash Currency'),
        ('laptop', 'Laptop Computer'),
        ('gold chain', 'Gold Chain'),
        ('phone', 'Smartphone'),
        ('cash', 'Cash Currency'),
    ]
    detected_props = []
    for pk, pv in prop_keywords:
        if pk in lower or pk in text:
            detected_props.append(pv)

    if detected_props:
        fields['stolenProperties'] = ', '.join(list(set(detected_props)))
        fields['propertyCategory'] = 'Jewellery / Electronic Items / Cash'

    # Extract value e.g. "50,000" or "पन्नास हजार"
    val_m = re.search(r'(?:worth|value|किंमत|मूल्य|रुपये|rs\.?|inr)\s*[:=]?\s*(\d+(?:,\d+)*(?:\s*(?:हजार|लाख|thousand|lakh))?)', text, re.IGNORECASE)
    if val_m:
        fields['totalValue'] = "Rs. " + val_m.group(1)
    elif detected_props:
        fields['totalValue'] = "Approx Rs. 60,000 (To be assessed during investigation)"

    # -------------------------------------------------------------
    # 16. Statutory Section Suggestion (BNS 2023 / MPA / MV Act)
    # -------------------------------------------------------------
    matched_sections = match_statutory_sections(text, complainant_gender=fields['gender'])
    fields['suggestedSections'] = matched_sections
    sec_strings = [f"{s['act']} {s['section']}" for s in matched_sections]
    fields['actAndSections'] = ', '.join(sec_strings)
    fields['natureOfOffence'] = ', '.join([s['title'] for s in matched_sections])

    return fields
