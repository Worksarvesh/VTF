"""
FastAPI APIRouter for Voice-to-FIR System.
Can be mounted directly into FastAPI applications:
    app.include_router(voice_to_fir_router, prefix="/voice-to-fir")
Or run standalone via standalone_service.py.
"""

import os
from fastapi import APIRouter, Request, Query
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, JSONResponse

try:
    from .extractor_py import extract_fir_fields
    from .legal_db import search_statutes, match_statutory_sections
    from .legal_glossary import search_glossary, get_categories
    from .normalizer import normalize_intake_text
    from .place_match import DISTRICTS, entries
    from .transcriber import transcribe_audio_pcm
    from .pms_connector import convert_fir_to_pms_case
except (ImportError, ValueError):
    from extractor_py import extract_fir_fields
    from legal_db import search_statutes, match_statutory_sections
    from legal_glossary import search_glossary, get_categories
    from normalizer import normalize_intake_text
    from place_match import DISTRICTS, entries
    from transcriber import transcribe_audio_pcm
    from pms_connector import convert_fir_to_pms_case

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
INDEX_HTML_PATH = os.path.join(STATIC_DIR, "index.html")

voice_to_fir_router = APIRouter()

QA_QUESTIONS = [
    {
        "id": "district",
        "target_field": "district",
        "label": "1. District (जिल्हा)",
        "label_hi": "जिला",
        "prompt_mr": "तुमचा जिल्हा (District) कोणता आहे?",
        "prompt_hi": "आपकी डिस्ट्रिक्ट (District) कौन सी है?",
        "prompt_en": "Which District does this incident belong to?",
        "placeholder": "उदा. नागपूर / Pune / Mumbai",
    },
    {
        "id": "policeStation",
        "target_field": "policeStation",
        "label": "2. Police Station (पोलीस ठाणे)",
        "label_hi": "थाना",
        "prompt_mr": "पोलीस ठाणे (Police Station) कोणते आहे?",
        "prompt_hi": "पुलिस स्टेशन / थाना कौन सा है?",
        "prompt_en": "Which Police Station jurisdiction is this?",
        "placeholder": "उदा. सदर पोलीस स्टेशन / Sitabuldi PS",
    },
    {
        "id": "complainantName",
        "target_field": "complainantName",
        "label": "3. Complainant Name (तक्रारदाराचे नाव)",
        "label_hi": "शिकायतकर्ता का नाम",
        "prompt_mr": "तक्रारदाराचे (Complainant) पूर्ण नाव काय आहे?",
        "prompt_hi": "शिकायतकर्ता का पूरा नाम क्या है?",
        "prompt_en": "What is the full name of the complainant?",
        "placeholder": "उदा. अमोल तायडे / निलेश पाटील",
    },
    {
        "id": "gender",
        "target_field": "gender",
        "type": "choice",
        "no_voice": True,
        "options": ["Male", "Female", "Other"],
        "label": "4. Gender (तक्रारदाराचे लिंग)",
        "label_hi": "शिकायतकर्ता का लिंग",
        "prompt_mr": "तक्रारदाराचे लिंग (Gender) कोणते आहे? (खालील पर्यायावर क्लिक करा)",
        "prompt_hi": "शिकायतकर्ता का लिंग (Gender) क्या है? (कृपया नीचे विकल्प चुनें)",
        "prompt_en": "What is the gender of the complainant? (Select option below)",
        "placeholder": "Click Male / Female / Other",
    },
    {
        "id": "fatherOrHusbandName",
        "target_field": "fatherOrHusbandName",
        "label": "5. Relative Name (वडिलांचे / पतीचे नाव)",
        "label_hi": "पिता / पति का नाम",
        "prompt_mr": "वडिलांचे किंवा पतीचे नाव काय आहे?",
        "prompt_hi": "पिता या पति का नाम क्या है?",
        "prompt_en": "What is the Father's or Husband's name?",
        "placeholder": "उदा. विजय पाटील",
    },
    {
        "id": "dobOrAge",
        "target_field": "dobOrAge",
        "label": "6. Age / DOB (वय किंवा जन्मतारीख)",
        "label_hi": "उम्र या जन्मतिथि",
        "prompt_mr": "तक्रारदाराचे वय किंवा जन्मतारीख काय आहे?",
        "prompt_hi": "शिकायतकर्ता की उम्र या जन्मतिथि क्या है?",
        "prompt_en": "What is the age or Date of Birth of the complainant?",
        "placeholder": "उदा. 32 वर्षे / 32 Years / 15/08/1992",
    },
    {
        "id": "occupation",
        "target_field": "occupation",
        "label": "7. Occupation (व्यवसाय / नोकरी)",
        "label_hi": "पेशा / नौकरी",
        "prompt_mr": "तक्रारदाराचा व्यवसाय (Occupation) काय आहे?",
        "prompt_hi": "शिकायतकर्ता का पेशा / व्यवसाय क्या है?",
        "prompt_en": "What is the occupation or profession of the complainant?",
        "placeholder": "उदा. व्यापारी / शेतकरी / Private Job / Housewife / Engineer",
    },
    {
        "id": "uidNo",
        "target_field": "uidNo",
        "label": "8. Aadhaar / UID (आधार क्रमांक)",
        "label_hi": "आधार नंबर",
        "prompt_mr": "तक्रारदाराचा १२ अंकी आधार कार्ड नंबर काय आहे?",
        "prompt_hi": "शिकायतकर्ता का 12 अंकों का आधार नंबर क्या है?",
        "prompt_en": "What is the 12-digit Aadhaar / UID number of the complainant?",
        "placeholder": "उदा. 123456789012 (Optional / गैर-अनिवार्य)",
    },
    {
        "id": "address",
        "target_field": "address",
        "label": "9. Address (पत्ता)",
        "label_hi": "पता",
        "prompt_mr": "राहण्याचा पत्ता काय आहे?",
        "prompt_hi": "वर्तमान पता क्या है?",
        "prompt_en": "What is the residential address?",
        "placeholder": "उदा. प्लॉट १२, शिवाजी नगर, सदर, नागपूर",
    },
    {
        "id": "phone",
        "target_field": "phone",
        "label": "10. Mobile (मोबाईल)",
        "label_hi": "मोबाइल",
        "prompt_mr": "१० अंकी मोबाईल नंबर काय आहे?",
        "prompt_hi": "10 अंकों का मोबाइल नंबर क्या है?",
        "prompt_en": "What is the 10-digit mobile number?",
        "placeholder": "उदा. ९८२२०१२३४५",
    },
    {
        "id": "occurrenceDateTime",
        "target_field": "dateOfOccurrence",
        "label": "11. Occurrence Date & Time (तारीख व वेळ)",
        "label_hi": "तारीख और समय",
        "prompt_mr": "घटनेची तारीख आणि वेळ काय होती? (सकाळी / दुपारी / संध्याकाळी / रात्री)",
        "prompt_hi": "घटना की तारीख और समय क्या था? (सुबह / दोपहर / शाम / रात)",
        "prompt_en": "What was the date and time of the occurrence? (Morning / Afternoon / Evening / Night)",
        "placeholder": "उदा. 12 सितंबर काल रात्री ९ वाजता / 12/09/2026 14:00 hrs",
    },
    {
        "id": "placeOfOccurrence",
        "target_field": "placeOfOccurrence",
        "label": "12. Place of Occurrence (घटनास्थळ)",
        "label_hi": "घटनास्थल",
        "prompt_mr": "घटना कोणत्या ठिकाणी घडली? (नेमके घटनास्थळ पत्ता)",
        "prompt_hi": "घटना किस जगह / स्थल पर हुई? (सटीक स्थान)",
        "prompt_en": "Where did the incident take place? (Exact location)",
        "placeholder": "उदा. लिबर्टी चौकाजवळ, सदर, नागपूर",
    },
    {
        "id": "distanceFromPS",
        "target_field": "distanceFromPS",
        "label": "13. Distance & Direction from P.S. (पोलीस ठाण्यापासून अंतर व दिशा)",
        "label_hi": "थाने से दूरी और दिशा",
        "prompt_mr": "घटनास्थळ पोलीस ठाण्यापासून किती अंतरावर व कोणत्या दिशेला आहे?",
        "prompt_hi": "घटनास्थल पुलिस स्टेशन से कितनी दूरी और किस दिशा में है?",
        "prompt_en": "What is the approximate distance and direction from the Police Station?",
        "placeholder": "उदा. १.५ किमी पूर्व / 1.5 KM East / Beat No. 2",
    },
    {
        "id": "accusedDetails",
        "target_field": "accusedName",
        "label": "14. Accused Details & Suspects (आरोपीचे वर्णन)",
        "label_hi": "आरोपी का हुलिया",
        "prompt_mr": "आरोपी कोण आहे किंवा त्याचे वर्णन काय आहे? (नाव, हुलिया, दुचाकी, शस्त्र)",
        "prompt_hi": "आरोपी कौन है या उसका हुलिया क्या है? (नाम, गाड़ी, हथियार का विवरण)",
        "prompt_en": "Who is the accused, or what is their physical description / vehicle?",
        "placeholder": "उदा. २ अज्ञात इसम, काळ्या रंगाची पल्सर दुचाकी / Known: रमेश पाटील",
    },
    {
        "id": "delayReasons",
        "target_field": "delayReasons",
        "label": "15. Reasons for Delay (तक्रार देण्यास उशीर झाल्याची कारणे)",
        "label_hi": "शिकायत में देरी के कारण",
        "prompt_mr": "पोलीस ठाण्यात तक्रार देण्यास काही उशीर झाला असल्यास कारण काय?",
        "prompt_hi": "शिकायत दर्ज कराने में देरी का कोई विशेष कारण (यदि कोई हो)?",
        "prompt_en": "Reasons for delay in reporting the incident (if any)?",
        "placeholder": "उदा. काही नाही (None) / रुग्णालयात उपचार घेत असल्याने",
    },
    {
        "id": "stolenProperties",
        "target_field": "stolenProperties",
        "label": "16. Stolen Property & Value (चोरीला गेलेला मुद्देमाल व किंमत)",
        "label_hi": "चोरी हुआ सामान और कीमत",
        "prompt_mr": "काही चोरी किंवा मालमत्तेचे नुकसान झाले का? किंमत किती आहे?",
        "prompt_hi": "क्या कोई चोरी या नुकसान हुआ? अनुमानित मूल्य कितना है?",
        "prompt_en": "Was there any property stolen or damaged? Estimated value?",
        "placeholder": "उदा. १० ग्रॅम सोन्याची चेन किंमत ५० हजार रुपये",
    },
    {
        "id": "firContents",
        "target_field": "firContents",
        "label": "17. Full Incident Narration (संपूर्ण हकीकत / जबानी)",
        "label_hi": "पूरी घटना / बयान",
        "prompt_mr": "संपूर्ण घटना सविस्तर सांगा, नेमके काय घडले होते?",
        "prompt_hi": "पूरी घटना विस्तार से बताएं, वास्तव में क्या हुआ था?",
        "prompt_en": "Please narrate the entire incident statement in full detail.",
        "placeholder": "मी पायी जात असताना पाठीमागून दुचाकीवर दोन इसम आले व त्यांनी...",
    },
    {
        "id": "ioAssignment",
        "target_field": "ioName",
        "label": "18. Investigating Officer Assigned (तपास अधिकारी - I.O.)",
        "label_hi": "जांच अधिकारी - I.O.",
        "prompt_mr": "या गुन्ह्याचा तपास कोणत्या तपास अधिकाऱ्याकडे (I.O.) सोपवायचा आहे?",
        "prompt_hi": "इस मामले की जांच किस जांच अधिकारी (I.O.) को सौंपी जा रही है?",
        "prompt_en": "Which Investigating Officer (I.O.) is assigned to this case?",
        "placeholder": "उदा. PSI आर. बी. देशमुख / PI एस. के. शिंदे",
    }
]

@voice_to_fir_router.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serves the complete 4-stage Voice-to-FIR UI."""
    if os.path.exists(INDEX_HTML_PATH):
        with open(INDEX_HTML_PATH, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h3>Voice-to-FIR index.html not found</h3>", status_code=404)

@voice_to_fir_router.get("/api/qa_prompts")
async def get_qa_prompts():
    return JSONResponse(content=QA_QUESTIONS)

@voice_to_fir_router.post("/api/normalize")
async def api_normalize(request: Request):
    data = await request.json()
    text = data.get("text", "")
    target_field = data.get("target_field", "")
    normalized = normalize_intake_text(text, target_field)
    return JSONResponse(content={"normalized": normalized})

@voice_to_fir_router.post("/api/transcribe_audio")
async def api_transcribe(request: Request):
    audio_bytes = await request.body()
    lang = request.query_params.get("lang", "mr")
    more = {k: request.query_params.get(k, "") for k in ("state", "district", "last")}
    result = await run_in_threadpool(transcribe_audio_pcm, audio_bytes, lang, request.query_params.get("field", ""), **more)
    return JSONResponse(content=result)

@voice_to_fir_router.get("/api/places")
async def api_places():
    """Every district of India with the station names we have for it"""
    return JSONResponse(content={d: [e["show"] for e in entries("station", district=d)] for d in sorted(DISTRICTS)})

@voice_to_fir_router.post("/api/extract")
async def api_extract(request: Request):
    data = await request.json()
    text = data.get("text", "")
    lang = data.get("lang", "mr")
    extracted = extract_fir_fields(text, lang, data.get("state", ""), data.get("district", ""))
    return JSONResponse(content=extracted)

@voice_to_fir_router.get("/api/search_laws")
async def api_search_laws(q: str = "", limit: int = 15):
    results = search_statutes(q, limit)
    return JSONResponse(content=results)

@voice_to_fir_router.post("/api/suggest_sections")
async def api_suggest_sections(request: Request):
    data = await request.json()
    text = data.get("text", "")
    gender = data.get("gender", "")
    suggestions = match_statutory_sections(text, gender)
    return JSONResponse(content=suggestions)

@voice_to_fir_router.get("/api/glossary")
async def api_glossary(q: str = "", category: str = "all", limit: int = 60):
    results = search_glossary(q, category, limit)
    return JSONResponse(content=results)

@voice_to_fir_router.get("/api/glossary_categories")
async def api_glossary_categories():
    categories = get_categories()
    return JSONResponse(content=categories)

@voice_to_fir_router.post("/api/pms_export")
async def api_pms_export(request: Request):
    """Converts FORM-IF1 docket into PMS CaseRecord JSON format."""
    data = await request.json()
    pms_case = convert_fir_to_pms_case(data)
    return JSONResponse(content=pms_case)

LATEST_SYNCED_CASE = {}

@voice_to_fir_router.post("/api/sync_case")
async def api_sync_case(request: Request):
    global LATEST_SYNCED_CASE
    data = await request.json()
    LATEST_SYNCED_CASE = data
    try:
        persist_path = os.path.join(STATIC_DIR, "latest_synced_case.json")
        with open(persist_path, "w", encoding="utf-8") as f:
            import json
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[!] Warning saving latest_synced_case.json: {e}")
    return JSONResponse(content={"status": "success", "message": "Case synced with PMS", "data": data})

@voice_to_fir_router.get("/api/latest_synced_case")
async def api_get_latest_synced_case():
    global LATEST_SYNCED_CASE
    if not LATEST_SYNCED_CASE:
        persist_path = os.path.join(STATIC_DIR, "latest_synced_case.json")
        if os.path.exists(persist_path):
            try:
                with open(persist_path, "r", encoding="utf-8") as f:
                    import json
                    LATEST_SYNCED_CASE = json.load(f)
            except Exception:
                pass
    return JSONResponse(content=LATEST_SYNCED_CASE or {})

