import asyncio
import io
import json
import os
import sys
import threading
import datetime
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import faster_whisper
import vosk
import numpy as np


from extractor_py import extract_fir_fields
from legal_db import LEGAL_SECTIONS, search_statutes, match_statutory_sections
from legal_glossary import search_glossary, get_categories
from normalizer import normalize_intake_text, convert_spoken_date, convert_spoken_numbers, correct_phonetics

app = FastAPI(title="Voice-to-FIR System (FORM-IF1 Section 173 BNSS)")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Initialize Faster-Whisper Small Model on CPU (Int8 Quantized, 6 CPU threads)
print("[+] Loading Faster-Whisper Small model on CPU (int8, 6 threads)...")
whisper_model = faster_whisper.WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=6)
print("[+] Faster-Whisper Small loaded successfully!")


loaded_vosk_models = {}

def get_vosk_model(lang_code):
    if lang_code in loaded_vosk_models:
        return loaded_vosk_models[lang_code]
    folder_map = {
        'hi': 'vosk-model-small-hi-0.22',
        'en-in': 'vosk-model-small-en-in-0.4',
        'te': 'vosk-model-small-te-0.42',
        'gu': 'vosk-model-small-gu-0.42',
        'mr': 'vosk-model-small-hi-0.22',
    }
    folder = folder_map.get(lang_code, 'vosk-model-small-hi-0.22')
    path = os.path.join(MODELS_DIR, folder)
    if os.path.exists(path):
        try:
            m = vosk.Model(path)
            loaded_vosk_models[lang_code] = m
            return m
        except Exception:
            return None
    return None

WHISPER_INITIAL_PROMPTS = {

    "mr": "महाराष्ट्र पोलीस, प्रथम खबर अहवाल, एफआयआर, कलम, तक्रारदार अमोल तायडे, पत्ता, मोबाईल नंबर 9822012345, दिनांक 12/09/2026, वेळ रात्री 9 वाजता, आरोपी अज्ञात इसम, चोरी, जबरी चोरी, मुद्देमाल पन्नास हजार रुपये, नागपूर, सीताबर्डी, सदर पोलीस स्टेशन, चौक, प्लॉट नंबर.",
    "hi": "प्रथम सूचना रिपोर्ट, एफआईआर, शिकायतकर्ता, पिता का नाम, वर्तमान पता, मोबाइल नंबर 9822012345, दिनांक 12/09/2026, समय रात 9 बजे, घटनास्थल, आरोपी अज्ञात, चोरी, स्नैचिंग, सामान कीमत पचास हजार रुपये, धारा बीएनएस 2023, थाना, नागपुर.",
    "en": "First Information Report, FORM-IF1, Section 173 BNSS, Complainant name, relative name, address, phone 9822012345, occurrence date 12/09/2026, time 21:00 hrs, place of occurrence, accused, stolen property, Bharatiya Nyaya Sanhita, police station."
}

# Guided Q&A Assistant Prompts - Complete Coverage of FORM-IF1 Fields
QA_QUESTIONS = [
    {
        "id": "district",
        "target_field": "district",
        "label": "1. District (जिल्हा)",
        "prompt_mr": "तुमचा जिल्हा (District) कोणता आहे?",
        "prompt_hi": "आपकी डिस्ट्रिक्ट (District) कौन सी है?",
        "prompt_en": "Which District does this incident belong to?",
        "placeholder": "उदा. नागपूर / Pune / Mumbai",
    },
    {
        "id": "policeStation",
        "target_field": "policeStation",
        "label": "2. Police Station (पोलीस ठाणे)",
        "prompt_mr": "पोलीस ठाणे (Police Station) कोणते आहे?",
        "prompt_hi": "पुलिस स्टेशन / थाना कौन सा है?",
        "prompt_en": "Which Police Station jurisdiction is this?",
        "placeholder": "उदा. सदर पोलीस स्टेशन / Sitabuldi PS",
    },
    {
        "id": "complainantName",
        "target_field": "complainantName",
        "label": "3. Complainant Name (तक्रारदाराचे नाव)",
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
        "prompt_mr": "तक्रारदाराचे लिंग (Gender) कोणते आहे? (खालील पर्यायावर क्लिक करा)",
        "prompt_hi": "शिकायतकर्ता का लिंग (Gender) क्या है? (कृपया नीचे विकल्प चुनें)",
        "prompt_en": "What is the gender of the complainant? (Select option below)",
        "placeholder": "Click Male / Female / Other",
    },
    {
        "id": "fatherOrHusbandName",
        "target_field": "fatherOrHusbandName",
        "label": "5. Relative Name (वडिलांचे / पतीचे नाव)",
        "prompt_mr": "वडिलांचे किंवा पतीचे नाव काय आहे?",
        "prompt_hi": "पिता या पति का नाम क्या है?",
        "prompt_en": "What is the Father's or Husband's name?",
        "placeholder": "उदा. विजय पाटील",
    },
    {
        "id": "dobOrAge",
        "target_field": "dobOrAge",
        "label": "6. Age / DOB (वय किंवा जन्मतारीख)",
        "prompt_mr": "तक्रारदाराचे वय किंवा जन्मतारीख काय आहे?",
        "prompt_hi": "शिकायतकर्ता की उम्र या जन्मतिथि क्या है?",
        "prompt_en": "What is the age or Date of Birth of the complainant?",
        "placeholder": "उदा. 32 वर्षे / 32 Years / 15/08/1992",
    },
    {
        "id": "occupation",
        "target_field": "occupation",
        "label": "7. Occupation (व्यवसाय / नोकरी)",
        "prompt_mr": "तक्रारदाराचा व्यवसाय (Occupation) काय आहे?",
        "prompt_hi": "शिकायतकर्ता का पेशा / व्यवसाय क्या है?",
        "prompt_en": "What is the occupation or profession of the complainant?",
        "placeholder": "उदा. व्यापारी / शेतकरी / Private Job / Housewife / Engineer",
    },
    {
        "id": "uidNo",
        "target_field": "uidNo",
        "label": "8. Aadhaar / UID (आधार क्रमांक)",
        "prompt_mr": "तक्रारदाराचा १२ अंकी आधार कार्ड नंबर काय आहे?",
        "prompt_hi": "शिकायतकर्ता का 12 अंकों का आधार नंबर क्या है?",
        "prompt_en": "What is the 12-digit Aadhaar / UID number of the complainant?",
        "placeholder": "उदा. 123456789012 (Optional / गैर-अनिवार्य)",
    },
    {
        "id": "addressAndPhone",
        "target_field": "address",
        "label": "9. Address & Mobile (पत्ता व मोबाईल)",
        "prompt_mr": "राहण्याचा पत्ता आणि १० अंकी मोबाईल नंबर काय आहे?",
        "prompt_hi": "वर्तमान पता और 10 अंकों का मोबाइल नंबर क्या है?",
        "prompt_en": "What is the residential address and 10-digit mobile number?",
        "placeholder": "उदा. प्लॉट १२, शिवाजी नगर, सदर, नागपूर, मोबाईल ९८२२०१२३४५",
    },
    {
        "id": "occurrenceDateTime",
        "target_field": "dateOfOccurrence",
        "label": "10. Occurrence Date & Time (तारीख व वेळ)",
        "prompt_mr": "घटनेची तारीख आणि वेळ काय होती? (सकाळी / दुपारी / संध्याकाळी / रात्री)",
        "prompt_hi": "घटना की तारीख और समय क्या था? (सुबह / दोपहर / शाम / रात)",
        "prompt_en": "What was the date and time of the occurrence? (Morning / Afternoon / Evening / Night)",
        "placeholder": "उदा. 12 सितंबर काल रात्री ९ वाजता / 12/09/2026 14:00 hrs",
    },
    {
        "id": "placeOfOccurrence",
        "target_field": "placeOfOccurrence",
        "label": "11. Place of Occurrence (घटनास्थळ)",
        "prompt_mr": "घटना कोणत्या ठिकाणी घडली? (नेमके घटनास्थळ पत्ता)",
        "prompt_hi": "घटना किस जगह / स्थल पर हुई? (सटीक स्थान)",
        "prompt_en": "Where did the incident take place? (Exact location)",
        "placeholder": "उदा. लिबर्टी चौकाजवळ, सदर, नागपूर",
    },
    {
        "id": "distanceFromPS",
        "target_field": "distanceFromPS",
        "label": "12. Distance & Direction from P.S. (पोलीस ठाण्यापासून अंतर व दिशा)",
        "prompt_mr": "घटनास्थळ पोलीस ठाण्यापासून किती अंतरावर व कोणत्या दिशेला आहे?",
        "prompt_hi": "घटनास्थल पुलिस स्टेशन से कितनी दूरी और किस दिशा में है?",
        "prompt_en": "What is the approximate distance and direction from the Police Station?",
        "placeholder": "उदा. १.५ किमी पूर्व / 1.5 KM East / Beat No. 2",
    },
    {
        "id": "accusedDetails",
        "target_field": "accusedName",
        "label": "13. Accused Details & Suspects (आरोपीचे वर्णन)",
        "prompt_mr": "आरोपी कोण आहे किंवा त्याचे वर्णन काय आहे? (नाव, हुलिया, दुचाकी, शस्त्र)",
        "prompt_hi": "आरोपी कौन है या उसका हुलिया क्या है? (नाम, गाड़ी, हथियार का विवरण)",
        "prompt_en": "Who is the accused, or what is their physical description / vehicle?",
        "placeholder": "उदा. २ अज्ञात इसम, काळ्या रंगाची पल्सर दुचाकी / Known: रमेश पाटील",
    },
    {
        "id": "delayReasons",
        "target_field": "delayReasons",
        "label": "14. Reasons for Delay (तक्रार देण्यास उशीर झाल्याची कारणे)",
        "prompt_mr": "पोलीस ठाण्यात तक्रार देण्यास काही उशीर झाला असल्यास कारण काय?",
        "prompt_hi": "शिकायत दर्ज कराने में देरी का कोई विशेष कारण (यदि कोई हो)?",
        "prompt_en": "Reasons for delay in reporting the incident (if any)?",
        "placeholder": "उदा. काही नाही (None) / रुग्णालयात उपचार घेत असल्याने",
    },
    {
        "id": "stolenProperties",
        "target_field": "stolenProperties",
        "label": "15. Stolen Property & Value (चोरीला गेलेला मुद्देमाल व किंमत)",
        "prompt_mr": "काही चोरी किंवा मालमत्तेचे नुकसान झाले का? किंमत किती आहे?",
        "prompt_hi": "क्या कोई चोरी या नुकसान हुआ? अनुमानित मूल्य कितना है?",
        "prompt_en": "Was there any property stolen or damaged? Estimated value?",
        "placeholder": "उदा. १० ग्रॅम सोन्याची चेन किंमत ५० हजार रुपये",
    },
    {
        "id": "firContents",
        "target_field": "firContents",
        "label": "16. Full Incident Narration (संपूर्ण हकीकत / जबानी)",
        "prompt_mr": "संपूर्ण घटना सविस्तर सांगा, नेमके काय घडले होते?",
        "prompt_hi": "पूरी घटना विस्तार से बताएं, वास्तव में क्या हुआ था?",
        "prompt_en": "Please narrate the entire incident statement in full detail.",
        "placeholder": "मी पायी जात असताना पाठीमागून दुचाकीवर दोन इसम आले व त्यांनी...",
    },
    {
        "id": "ioAssignment",
        "target_field": "ioName",
        "label": "17. Investigating Officer Assigned (तपास अधिकारी - I.O.)",
        "prompt_mr": "या गुन्ह्याचा तपास कोणत्या तपास अधिकाऱ्याकडे (I.O.) सोपवायचा आहे?",
        "prompt_hi": "इस मामले की जांच किस जांच अधिकारी (I.O.) को सौंपी जा रही है?",
        "prompt_en": "Which Investigating Officer (I.O.) is assigned to this case?",
        "placeholder": "उदा. PSI आर. बी. देशमुख / PI एस. के. शिंदे",
    }
]

@app.get("/api/qa_prompts")
async def get_qa_prompts():
    return JSONResponse(content=QA_QUESTIONS)

@app.post("/api/normalize")
async def api_normalize(request: Request):
    data = await request.json()
    text = data.get("text", "")
    target_field = data.get("target_field", "")
    normalized = normalize_intake_text(text, target_field)
    return JSONResponse(content={"normalized": normalized})

@app.post("/api/transcribe_audio")
async def api_transcribe_audio(request: Request):
    """
    High-accuracy offline audio transcription via Faster-Whisper Small Model (int8).
    Includes automatic gain control, volume normalization, and domain initial prompt.
    """
    audio_bytes = await request.body()
    if len(audio_bytes) < 3000:
        return JSONResponse(content={"text": "", "raw": ""})

    lang = request.query_params.get("lang", "mr")
    target_field = request.query_params.get("field", "")

    w_lang = "mr" if lang == "mr" else ("hi" if lang == "hi" else ("en" if lang == "en-in" else lang))
    prompt = WHISPER_INITIAL_PROMPTS.get(w_lang, WHISPER_INITIAL_PROMPTS["mr"])

    try:
        if audio_bytes.startswith(b'RIFF') and len(audio_bytes) > 44:
            pcm_bytes = audio_bytes[44:]
        else:
            pcm_bytes = audio_bytes

        audio_np = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0

        if len(audio_np) == 0:
            return JSONResponse(content={"text": "", "raw": ""})

        # Dynamic Audio Normalization: Boost faint speech signals so Whisper receives loud, clear audio
        peak = float(np.max(np.abs(audio_np)))
        if 0.01 < peak < 0.65:
            audio_np = audio_np * (0.85 / peak)

        segments, info = whisper_model.transcribe(
            audio_np,
            language=w_lang,
            initial_prompt=prompt,
            beam_size=5,
            best_of=5,
            temperature=0.0,
            condition_on_previous_text=False,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=700, speech_pad_ms=300)
        )
        raw_text = " ".join([s.text for s in segments]).strip()
        normalized = normalize_intake_text(raw_text, target_field)
        return JSONResponse(content={"text": normalized, "raw": raw_text})
    except Exception as e:
        print(f"[!] Whisper transcribe error: {e}")
        return JSONResponse(content={"error": str(e), "text": ""})


@app.post("/api/extract")
async def api_extract(request: Request):
    data = await request.json()
    text = data.get("text", "")
    lang = data.get("lang", "mr")
    extracted = extract_fir_fields(text, lang)
    return JSONResponse(content=extracted)

@app.get("/api/search_laws")
async def api_search_laws(q: str = "", limit: int = 15):
    results = search_statutes(q, limit)
    return JSONResponse(content=results)

@app.post("/api/suggest_sections")
async def api_suggest_sections(request: Request):
    data = await request.json()
    text = data.get("text", "")
    gender = data.get("gender", "")
    suggestions = match_statutory_sections(text, gender)
    return JSONResponse(content=suggestions)

@app.get("/api/glossary")
async def api_glossary(q: str = "", category: str = "all", limit: int = 60):
    results = search_glossary(q, category, limit)
    return JSONResponse(content=results)

@app.get("/api/glossary_categories")
async def api_glossary_categories():
    categories = get_categories()
    return JSONResponse(content=categories)

LATEST_SYNCED_CASE = {}

@app.post("/api/sync_case")
async def api_sync_case(request: Request):
    global LATEST_SYNCED_CASE
    data = await request.json()
    LATEST_SYNCED_CASE = data
    try:
        persist_path = os.path.join(BASE_DIR, "latest_synced_case.json")
        with open(persist_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[!] Warning saving latest_synced_case.json: {e}")
    return JSONResponse(content={"status": "success", "message": "Case synced with PMS", "data": data})

@app.get("/api/latest_synced_case")
async def api_get_latest_synced_case():
    global LATEST_SYNCED_CASE
    if not LATEST_SYNCED_CASE:
        persist_path = os.path.join(BASE_DIR, "latest_synced_case.json")
        if os.path.exists(persist_path):
            try:
                with open(persist_path, "r", encoding="utf-8") as f:
                    LATEST_SYNCED_CASE = json.load(f)
            except Exception:
                pass
    return JSONResponse(content=LATEST_SYNCED_CASE or {})

@app.websocket("/ws/mic")

async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    lang = websocket.query_params.get("lang", "mr")
    field = websocket.query_params.get("field", "")

    model = get_vosk_model(lang)
    rec = None
    if model:
        rec = vosk.KaldiRecognizer(model, 16000.0)
        rec.SetWords(True)

    try:
        while True:
            data = await websocket.receive_bytes()
            if rec:
                if rec.AcceptWaveform(data):
                    res = json.loads(rec.Result())
                    raw_text = res.get("text", "")
                    if raw_text:
                        normalized = normalize_intake_text(raw_text, field)
                        await websocket.send_text(json.dumps({
                            "type": "final",
                            "text": normalized,
                            "raw": raw_text
                        }))
                else:
                    partial = json.loads(rec.PartialResult())
                    p_text = partial.get("partial", "")
                    if p_text:
                        await websocket.send_text(json.dumps({
                            "type": "partial",
                            "text": p_text
                        }))
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"[WebSocket] Error: {e}")


# ==============================================================================
# FRONTEND UI: 4-STAGE PIPELINE (FAST, MODERN, OFFLINE)
# ==============================================================================

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Voice-to-FIR System | Police Management System (PMS)</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      --navy: #0D1B3E;
      --navy-mid: #1A237E;
      --navy-light: #283593;
      --police-gold: #FFB300;
      --gold-dark: #FF8F00;
      --gold-light: #FFD54F;
      --cyan-accent: #00BCD4;
      --accent-red: #D50000;
      --accent-green: #00C853;
      --accent-blue: #0288D1;
      --bg: #F0F4FF;
      --card-bg: #FFFFFF;
      --text: #0D1B3E;
      --text-muted: #546E7A;
      --border: #CFD8DC;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Poppins', 'Inter', 'Noto Sans Devanagari', sans-serif; }
    body { background-color: var(--bg); color: var(--text); padding-bottom: 60px; }

    /* Universal Input Text Visibility Rules */
    input, textarea, select {
      color: #0F172A !important;
      -webkit-text-fill-color: #0F172A !important;
      background-color: #FFFFFF !important;
      font-family: inherit;
    }
    input::placeholder, textarea::placeholder {
      color: #94A3B8 !important;
      -webkit-text-fill-color: #94A3B8 !important;
      opacity: 1 !important;
    }

    /* Top Bar */
    .navbar {
      background: linear-gradient(90deg, #0D1B3E 0%, #1A237E 100%);
      border-bottom: 2px solid var(--police-gold);
      color: white;
      padding: 10px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      box-shadow: 0 4px 16px rgba(13,27,62,0.25);
      position: sticky;
      top: 0;
      z-index: 100;
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .emblem {
      background: linear-gradient(135deg, #1A237E, #0D1B3E);
      border: 1.5px solid var(--police-gold);
      color: var(--police-gold);
      font-weight: 800;
      font-size: 12px;
      padding: 5px 10px;
      border-radius: 6px;
      letter-spacing: 0.5px;
      display: flex;
      align-items: center;
      gap: 6px;
      box-shadow: 0 2px 6px rgba(0,0,0,0.3);
    }
    .brand-title h1 { font-size: 16px; font-weight: 700; color: #FFFFFF; letter-spacing: 0.2px; }
    .brand-title p { font-size: 11px; color: #B0BEC5; }

    .btn-sync-pms {
      background: linear-gradient(135deg, #00C853, #009624);
      color: #FFFFFF !important;
      font-weight: 700;
      border: 1.5px solid #69F0AE;
      border-radius: 7px;
      padding: 8px 14px;
      font-size: 12.5px;
      display: flex;
      align-items: center;
      gap: 6px;
      cursor: pointer;
      box-shadow: 0 2px 10px rgba(0, 200, 83, 0.35);
      animation: pulseSync 2.5s infinite;
      transition: all 0.2s;
    }
    .btn-sync-pms:hover {
      transform: translateY(-1px);
      box-shadow: 0 4px 14px rgba(0, 200, 83, 0.55);
    }
    @keyframes pulseSync {
      0% { box-shadow: 0 0 0 0 rgba(0, 200, 83, 0.6); }
      70% { box-shadow: 0 0 0 8px rgba(0, 200, 83, 0); }
      100% { box-shadow: 0 0 0 0 rgba(0, 200, 83, 0); }
    }
    .btn-portal-back {
      background: rgba(255,255,255,0.12);
      color: #FFFFFF !important;
      font-weight: 600;
      border: 1px solid rgba(255,255,255,0.25);
      border-radius: 7px;
      padding: 8px 12px;
      font-size: 12px;
      display: flex;
      align-items: center;
      gap: 6px;
      cursor: pointer;
      transition: all 0.2s;
    }
    .btn-portal-back:hover {
      background: rgba(255,255,255,0.2);
      border-color: var(--police-gold);
    }

    /* Non-mandatory Format Validation Badges & Input Styles */
    .field-hint {
      font-size: 11px;
      font-weight: 600;
      margin-top: 3px;
      min-height: 14px;
      line-height: 1.25;
      display: block;
      transition: all 0.2s ease;
    }
    .field-hint.error {
      color: #D32F2F;
    }
    .field-hint.success {
      color: #2E7D32;
    }
    .input-invalid {
      border-color: #EF5350 !important;
      background-color: #FFF8F8 !important;
      box-shadow: 0 0 0 1px #EF5350 !important;
    }
    .input-valid {
      border-color: #66BB6A !important;
    }

    /* Gender Interactive Choice Pills */
    .gender-pill {
      flex: 1;
      min-width: 120px;
      padding: 12px 16px;
      font-size: 14px;
      font-weight: 700;
      border-radius: 8px;
      border: 2px solid #CBD5E1;
      background: #FFFFFF;
      color: #0D1B3E;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: all 0.2s ease;
    }
    .gender-pill:hover {
      border-color: #1A237E;
      background: #F0F4FF;
      transform: translateY(-1px);
    }
    .gender-pill.selected {
      border-color: #FFB300 !important;
      background: linear-gradient(135deg, #1A237E, #0D1B3E) !important;
      color: #FFFFFF !important;
      box-shadow: 0 4px 12px rgba(26,35,126,0.3) !important;
    }

    .nav-controls { display: flex; align-items: center; gap: 10px; }
    .lang-pill {
      background: rgba(255,255,255,0.1);
      padding: 6px 12px;
      border-radius: 20px;
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
    }
    .lang-pill select {
      background: transparent;
      border: none;
      color: white;
      font-weight: 600;
      cursor: pointer;
      outline: none;
    }
    .lang-pill select option { color: black; }

    /* 4-Stage Stepper Bar */
    .stepper-bar {
      background: white;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: center;
      padding: 10px 16px;
      gap: 12px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.05);
      position: sticky;
      top: 60px;
      z-index: 90;
    }
    .step-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 18px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 14px;
      font-weight: 600;
      color: var(--text-muted);
      transition: all 0.2s ease;
      border: 1px solid transparent;
    }
    .step-item:hover { background: #F1F5F9; color: var(--navy); }
    .step-item.active {
      background: var(--navy-light);
      color: #FFFFFF;
      border-color: var(--police-gold);
    }
    .step-num {
      width: 24px;
      height: 24px;
      border-radius: 50%;
      background: #E2E8F0;
      color: #475569;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      font-weight: 700;
    }
    .step-item.active .step-num {
      background: var(--police-gold);
      color: var(--navy);
    }

    /* Main Container */
    .container { max-width: 1100px; margin: 24px auto; padding: 0 16px; }

    /* Stage Views */
    .stage-view { display: none; }
    .stage-view.active { display: block; animation: fadeIn 0.25s ease-in-out; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }

    /* Stage 1: Q&A Wizard */
    .qa-card {
      background: white;
      border-radius: 12px;
      padding: 24px;
      box-shadow: 0 4px 14px rgba(0,0,0,0.06);
      border: 1px solid var(--border);
    }
    .qa-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 2px solid #F1F5F9;
      padding-bottom: 14px;
      margin-bottom: 20px;
    }
    .qa-progress-info { font-size: 14px; font-weight: 600; color: var(--text-muted); }
    .qa-mode-toggle { display: flex; gap: 8px; }
    .btn-toggle {
      padding: 6px 14px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: #F8FAFC;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }
    .btn-toggle.active { background: var(--navy); color: white; border-color: var(--navy); }

    .question-box {
      background: #F8FAFC;
      border-left: 5px solid var(--police-gold);
      padding: 18px 22px;
      border-radius: 0 10px 10px 0;
      margin-bottom: 20px;
    }
    .question-title { font-size: 13px; font-weight: 700; color: var(--police-gold); text-transform: uppercase; letter-spacing: 0.5px; }
    .question-text { font-size: 20px; font-weight: 700; color: var(--navy); margin-top: 6px; }
    .question-subtext { font-size: 14px; color: var(--text-muted); margin-top: 4px; }

    .qa-interactive-row {
      display: flex;
      gap: 18px;
      align-items: stretch;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }
    .answer-input-wrap { flex: 1; min-width: 320px; display: flex; flex-direction: column; gap: 8px; }
    .answer-textarea {
      width: 100%;
      height: 110px;
      padding: 14px;
      border-radius: 8px;
      border: 2px solid var(--border);
      font-size: 16px;
      font-weight: 600;
      color: #0F172A !important;
      -webkit-text-fill-color: #0F172A !important;
      background: #FFFFFF !important;
      line-height: 1.5;
      resize: vertical;
      outline: none;
      transition: border-color 0.2s;
    }
    .answer-textarea:focus {
      border-color: var(--accent-blue);
      color: #000000 !important;
      -webkit-text-fill-color: #000000 !important;
      background: #FFFFFF !important;
    }


    .mic-control-box {
      width: 250px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: #F1F5F9;
      border-radius: 10px;
      padding: 16px;
      gap: 12px;
    }
    .btn-mic-large {
      width: 64px;
      height: 64px;
      border-radius: 50%;
      background: var(--navy);
      color: white;
      border: none;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 26px;
      cursor: pointer;
      box-shadow: 0 4px 10px rgba(10,25,47,0.3);
      transition: all 0.2s ease;
    }
    .btn-mic-large:hover { transform: scale(1.05); }
    .btn-mic-large.recording {
      background: var(--accent-red);
      animation: pulseRecord 1.2s infinite;
    }
    @keyframes pulseRecord {
      0% { box-shadow: 0 0 0 0 rgba(211,47,47,0.6); }
      70% { box-shadow: 0 0 0 16px rgba(211,47,47,0); }
      100% { box-shadow: 0 0 0 0 rgba(211,47,47,0); }
    }
    .vu-meter-wrap { width: 100%; text-align: center; }
    .vu-bar {
      width: 100%;
      height: 8px;
      background: #CBD5E1;
      border-radius: 4px;
      overflow: hidden;
      margin-top: 4px;
    }
    .vu-level { height: 100%; width: 0%; background: linear-gradient(90deg, #10B981, #F59E0B, #EF4444); transition: width 0.08s; }
    .vu-text { font-size: 11px; font-weight: 700; color: #475569; }

    .qa-nav-buttons {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 24px;
      padding-top: 16px;
      border-top: 1px solid var(--border);
    }
    .btn {
      padding: 10px 20px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      border: none;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s;
    }
    .btn-outline { background: white; border: 1px solid #CBD5E1; color: var(--text); }
    .btn-outline:hover { background: #F8FAFC; }
    .btn-primary { background: var(--navy); color: white; }
    .btn-primary:hover { background: var(--navy-light); }
    .btn-gold { background: var(--police-gold); color: var(--navy); font-weight: 700; }
    .btn-gold:hover { filter: brightness(0.95); }
    .btn-danger { background: #DC2626; color: white; font-weight: 600; }
    .btn-danger:hover { background: #B91C1C; }

    /* Stage 2: FORM-IF1 Document */
    .fir-document {
      background: white;
      border: 2px solid #334155;
      padding: 30px 40px;
      border-radius: 8px;
      box-shadow: 0 4px 16px rgba(0,0,0,0.08);
      color: #0F172A;
      line-height: 1.4;
    }
    .fir-doc-header {
      text-align: center;
      border-bottom: 2px solid #0F172A;
      padding-bottom: 12px;
      margin-bottom: 16px;
    }
    .fir-doc-header h2 { font-size: 16px; font-weight: 800; letter-spacing: 0.5px; }
    .fir-doc-header h3 { font-size: 14px; font-weight: 700; margin: 3px 0; color: #1E293B; }
    .fir-doc-header p { font-size: 12px; color: #475569; }

    .doc-item {
      margin-bottom: 14px;
      padding-bottom: 12px;
      border-bottom: 1px dashed #CBD5E1;
    }
    .doc-item-num { font-weight: 800; color: #0F172A; margin-right: 6px; }
    .doc-item-label { font-weight: 700; font-size: 14px; }
    .doc-grid-row {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 12px;
      margin-top: 6px;
    }
    .doc-field-cell { font-size: 13px; }
    .doc-field-cell span.lbl { color: #64748B; font-weight: 500; }
    .doc-input {
      width: 100%;
      border: 1.5px solid #94A3B8 !important;
      padding: 7px 11px !important;
      border-radius: 5px;
      font-size: 13.5px !important;
      font-weight: 600 !important;
      color: #0F172A !important;
      -webkit-text-fill-color: #0F172A !important;
      background-color: #FFFFFF !important;
      margin-top: 3px;
      outline: none;
      box-shadow: inset 0 1px 2px rgba(0,0,0,0.04);
      transition: all 0.15s ease;
    }
    .doc-input:focus {
      border-color: #1D4ED8 !important;
      background-color: #FFFFFF !important;
      color: #000000 !important;
      -webkit-text-fill-color: #000000 !important;
      box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.15) !important;
    }


    /* Stage 3: Section Suggestion */
    .section-cards-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }
    .sec-card {
      background: white;
      border-radius: 10px;
      padding: 18px;
      border: 1px solid var(--border);
      box-shadow: 0 2px 8px rgba(0,0,0,0.05);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      border-left: 5px solid var(--accent-blue);
    }
    .sec-card.cognizable { border-left-color: var(--accent-red); }
    .sec-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px; }
    .sec-code { font-size: 18px; font-weight: 800; color: var(--navy); }
    .sec-badges { display: flex; gap: 6px; flex-wrap: wrap; }
    .badge {
      font-size: 11px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 4px;
    }
    .badge-cog { background: #FEE2E2; color: #991B1B; }
    .badge-noncog { background: #E0F2FE; color: #075985; }
    .badge-nonbail { background: #FFEDD5; color: #9A3412; }
    .badge-bail { background: #DCFCE7; color: #166534; }
    .sec-title { font-size: 14px; font-weight: 700; color: #1E293B; margin-bottom: 4px; }
    .sec-title-mr { font-size: 13px; font-weight: 600; color: #475569; margin-bottom: 8px; }
    .sec-punishment { font-size: 12px; color: #334155; margin-bottom: 8px; background: #F8FAFC; padding: 6px 10px; border-radius: 4px; }
    .sec-trigger { font-size: 12px; color: #0284C7; font-weight: 500; margin-bottom: 12px; }
    .sec-actions { display: flex; justify-content: flex-end; }

    .law-search-box {
      background: white;
      border-radius: 10px;
      padding: 18px;
      margin-bottom: 24px;
      border: 1px solid var(--border);
    }
    .search-input-wrap { display: flex; gap: 12px; margin-top: 10px; }
    .search-input {
      flex: 1;
      padding: 10px 14px;
      border: 1.5px solid #CBD5E1;
      border-radius: 6px;
      font-size: 14px;
      outline: none;
      color: #0F172A !important;
      -webkit-text-fill-color: #0F172A !important;
      background: #FFFFFF !important;
    }


    /* Stage 4: Investigation */
    .investigation-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 24px;
    }
    @media (max-width: 768px) { .investigation-grid { grid-template-columns: 1fr; } }
    .inv-card {
      background: white;
      border-radius: 10px;
      padding: 20px;
      border: 1px solid var(--border);
      box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .inv-card h3 { font-size: 16px; font-weight: 700; margin-bottom: 14px; color: var(--navy); border-bottom: 2px solid #F1F5F9; padding-bottom: 8px; }
    .checklist-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 0;
      border-bottom: 1px solid #F1F5F9;
      font-size: 13px;
    }
    .checklist-item input[type="checkbox"] { width: 16px; height: 16px; accent-color: var(--navy); cursor: pointer; }

    /* Glossary Modal Styles */
    .modal-overlay {
      position: fixed;
      top: 0; left: 0; right: 0; bottom: 0;
      background: rgba(15, 23, 42, 0.7);
      backdrop-filter: blur(4px);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 99999;
    }
    .modal-overlay.open { display: flex; }
    .modal-card {
      background: white;
      width: 92%;
      max-width: 1050px;
      max-height: 90vh;
      border-radius: 12px;
      display: flex;
      flex-direction: column;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
      overflow: hidden;
      animation: modalFadeIn 0.2s ease-out;
    }
    @keyframes modalFadeIn {
      from { opacity: 0; transform: scale(0.96); }
      to { opacity: 1; transform: scale(1); }
    }
    .modal-header {
      padding: 16px 24px;
      background: var(--navy);
      color: white;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .modal-header h3 { font-size: 18px; font-weight: 800; display: flex; align-items: center; gap: 8px; }
    .modal-close {
      background: rgba(255,255,255,0.15);
      border: none;
      color: white;
      font-size: 20px;
      width: 32px;
      height: 32px;
      border-radius: 6px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .modal-close:hover { background: rgba(255,255,255,0.3); }
    .modal-toolbar {
      padding: 14px 24px;
      background: #F8FAFC;
      border-bottom: 1px solid var(--border);
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;
    }
    .modal-search-input {
      flex: 1;
      min-width: 250px;
      padding: 9px 14px;
      border: 1px solid #CBD5E1;
      border-radius: 6px;
      font-size: 14px;
      outline: none;
      color: #0F172A !important;
      -webkit-text-fill-color: #0F172A !important;
      background: #FFFFFF !important;
    }
    .modal-search-input:focus { border-color: var(--navy-light); }
    .modal-cat-select {
      padding: 9px 14px;
      border: 1px solid #CBD5E1;
      border-radius: 6px;
      font-size: 13px;
      background: #FFFFFF !important;
      color: #0F172A !important;
      -webkit-text-fill-color: #0F172A !important;
      outline: none;
    }

    .modal-body {
      padding: 20px 24px;
      overflow-y: auto;
      flex: 1;
    }
    .glossary-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
      gap: 16px;
    }
    .glossary-card {
      background: #FFFFFF;
      border: 1px solid #E2E8F0;
      border-radius: 8px;
      padding: 16px;
      transition: all 0.2s;
      display: flex;
      flex-direction: column;
      box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .glossary-card:hover {
      border-color: #94A3B8;
      box-shadow: 0 4px 10px rgba(0,0,0,0.06);
    }
    .glossary-card-title {
      font-size: 16px;
      font-weight: 800;
      color: var(--navy);
      margin-bottom: 2px;
    }
    .glossary-subtitles {
      font-size: 12px;
      color: #64748B;
      font-weight: 600;
      margin-bottom: 8px;
    }
    .glossary-badges {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 10px;
    }
    .glossary-badge-cat {
      background: #EEF2F6;
      color: #1E293B;
      font-size: 11px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 4px;
    }
    .glossary-badge-statute {
      background: #FEF3C7;
      color: #92400E;
      font-size: 11px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 4px;
      border: 1px solid #FDE68A;
    }
    .glossary-def {
      font-size: 13px;
      color: #334155;
      line-height: 1.5;
      flex: 1;
      margin-bottom: 10px;
    }
    .glossary-note {
      background: #F0FDF4;
      border-left: 3px solid #16A34A;
      padding: 6px 10px;
      font-size: 12px;
      color: #15803D;
      border-radius: 0 4px 4px 0;
      line-height: 1.4;
    }

    /* Print Styles */
    @media print {

      body { background: white; padding: 0; }
      .navbar, .stepper-bar, .qa-card, .sec-card .sec-actions, .law-search-box, .qa-nav-buttons, .stage-nav-footer { display: none !important; }
      .container { max-width: 100%; margin: 0; padding: 0; }
      .stage-view { display: none !important; }
      #stage-2, #stage-4 { display: block !important; page-break-after: always; }
      .fir-document { border: none; box-shadow: none; padding: 0; }
    }
  </style>
</head>
<body>

  <!-- Top Navbar -->
  <header class="navbar">
    <div class="brand">
      <div class="emblem">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        <span>महाराष्ट्र पोलीस · PMS</span>
      </div>
      <div class="brand-title">
        <h1>Police Management System | Voice-to-FIR Workstation</h1>
        <p>FORM-IF1 under Section 173 BNSS · Bharatiya Nyaya Sanhita 2023 · Live PMS Synchronized</p>
      </div>
    </div>
    <div class="nav-controls">
      <!-- Engine Selector -->
      <div class="lang-pill" style="background:rgba(255, 179, 0, 0.18); border: 1px solid var(--police-gold);">
        <span>⚡ ASR Engine:</span>
        <select id="sttEngine" onchange="changeEngine(this.value)">
          <option value="whisper" selected>🤖 Faster-Whisper Small AI (Offline High-Accuracy)</option>
          <option value="chrome">🌐 Google Chrome Speech (Online High-Accuracy)</option>
          <option value="vosk">⚡ Vosk Offline (Legacy Fast)</option>
        </select>
      </div>

      <!-- Language Selector -->
      <div class="lang-pill">
        <span>🌐 भाषा:</span>
        <select id="appLang" onchange="changeLanguage(this.value)">
          <option value="mr" selected>Marathi (मराठी)</option>
          <option value="hi">Hindi (हिन्दी)</option>
          <option value="en-in">English (Indian)</option>
          <option value="gu">Gujarati (ગુજરાતી)</option>
          <option value="te">Telugu (తెలుగు)</option>
        </select>
      </div>

      <button class="btn btn-outline" onclick="openGlossaryModal()" title="Search FIR and Legal Terms Glossary" style="font-weight:700;">📖 Legal Terms</button>

      <!-- SYNC TO MAIN WEBSITE BUTTON (HERO ACTION) -->
      <button class="btn-sync-pms" onclick="syncWithPMSPortal()" title="Transmit case data directly to main Police Management System web portal">
        <span style="font-size:15px;">⚡</span>
        <span>Sync to PMS Website</span>
      </button>

      <!-- BACK TO MAIN PORTAL BUTTON -->
      <button class="btn-portal-back" onclick="returnToPMSPortal()" title="Return to Police Management System Portal (Tab 1)">
        <span>🏠</span>
        <span>Main Portal</span>
      </button>

      <button class="btn btn-danger" onclick="resetAllForm()" title="Clear and Start a completely new FIR">🔄 New FIR</button>
    </div>
  </header>

  <!-- PMS Live Sync Confirmation Modal -->
  <div id="pmsSyncModal" style="display:none; position:fixed; top:0; left:0; right:0; bottom:0; background:rgba(13,27,62,0.75); z-index:99999; align-items:center; justify-content:center;">
    <div style="background:white; border-radius:14px; max-width:500px; width:92%; padding:26px; text-align:center; box-shadow:0 12px 36px rgba(0,0,0,0.35); border-top:5px solid #00C853; animation: fadeIn 0.2s ease-out;">
      <div style="width:58px; height:58px; border-radius:50%; background:#E8F5E9; color:#00C853; font-size:30px; display:flex; align-items:center; justify-content:center; margin:0 auto 14px;">✓</div>
      <h3 style="font-size:19px; font-weight:800; color:#0D1B3E; margin-bottom:6px;">Synced with Police Management System!</h3>
      <p style="font-size:13px; color:#546E7A; margin-bottom:14px;">FIR docket has been pushed to your main PMS portal tab and local backend cache.</p>
      <div id="pmsSyncDetails" style="background:#F0F4FF; border:1px solid #CFD8DC; border-radius:8px; padding:12px 14px; margin-bottom:20px; text-align:left; font-size:12.5px; color:#1A237E; line-height:1.6;"></div>
      <div style="display:flex; gap:10px; justify-content:center;">
        <button class="btn btn-gold" onclick="returnToPMSPortal()" style="padding:9px 18px; font-weight:700; display:flex; align-items:center; gap:6px;">
          <span>Open Main PMS Portal</span>
          <span>➔</span>
        </button>
        <button class="btn btn-outline" onclick="closePMSSyncModal()" style="padding:9px 16px;">Continue in Voice Station</button>
      </div>
    </div>
  </div>


  <!-- 4-Stage Stepper -->
  <nav class="stepper-bar">
    <div class="step-item active" id="step-btn-1" onclick="switchStage(1)">
      <div class="step-num">1</div>
      <span>Detail Filling (डिटेल भरणे)</span>
    </div>
    <div class="step-item" id="step-btn-2" onclick="switchStage(2)">
      <div class="step-num">2</div>
      <span>FIR Form (FORM-IF1)</span>
    </div>
    <div class="step-item" id="step-btn-3" onclick="switchStage(3)">
      <div class="step-num">3</div>
      <span>Section Suggestion (कलमे / BNS)</span>
    </div>
    <div class="step-item" id="step-btn-4" onclick="switchStage(4)">
      <div class="step-num">4</div>
      <span>Investigation (तपास)</span>
    </div>
  </nav>

  <main class="container">

    <!-- ========================================================================= -->
    <!-- STAGE 1: DETAIL FILLING (GUIDED Q&A VOICE ASSISTANT) -->
    <!-- ========================================================================= -->
    <section class="stage-view active" id="stage-1">
      <div class="qa-card">
        <div class="qa-header">
          <div class="qa-progress-info" id="qaProgress">Question 1 of 10</div>
          <div class="qa-mode-toggle">
            <button class="btn-toggle active" id="btnModeQA" onclick="setQAMode('wizard')">🎙️ Guided Voice Q&A</button>
            <button class="btn-toggle" id="btnModeBulk" onclick="setQAMode('bulk')">📝 Free Narration Mode</button>
          </div>
        </div>

        <!-- Wizard Single Question View -->
        <div id="qaWizardView">
          <div class="question-box">
            <div class="question-title" id="qaCategory">STAGE 1: DETAIL INTAKE</div>
            <div class="question-text" id="qaQuestionText">तुमचा जिल्हा (District) कोणता आहे?</div>
            <div class="question-subtext" id="qaSubtext">Click the microphone to speak, or type directly. Mic is off until you click.</div>
          </div>

          <div class="qa-interactive-row">
            <div class="answer-input-wrap">
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <label style="font-size:13px; font-weight:600; color:#475569;" id="qaInputLabel">Your Answer (तुमचे उत्तर):</label>
                <button class="btn btn-outline" style="padding:2px 8px; font-size:11px;" id="btnNormalizeField" onclick="normalizeCurrentField()">✨ Auto-Format Digits / Date</button>
              </div>
              <textarea class="answer-textarea" id="qaCurrentAnswer" placeholder="उदा. नागपूर" onblur="normalizeCurrentField()"></textarea>
              <div id="qaGenderChoiceContainer" style="display:none; margin-top:10px;">
                <div style="font-size:12.5px; font-weight:700; color:#1A237E; margin-bottom:8px;">👇 Click to select Gender (Voice disabled):</div>
                <div style="display:flex; gap:10px; flex-wrap:wrap;">
                  <button type="button" class="gender-pill" id="btnGenderMale" onclick="selectGender('Male')">👨 Male (पुरुष)</button>
                  <button type="button" class="gender-pill" id="btnGenderFemale" onclick="selectGender('Female')">👩 Female (स्त्री)</button>
                  <button type="button" class="gender-pill" id="btnGenderOther" onclick="selectGender('Other')">⚧ Other (इतर)</button>
                </div>
              </div>
            </div>

            <div class="mic-control-box" id="qaMicBox">
              <button class="btn-mic-large" id="btnMicStage1" onclick="toggleMic()" title="Click to Record (Mic starts only when clicked)">🎙️</button>
              <div class="vu-meter-wrap">
                <span class="vu-text" id="qaMicStatus">Mic: Ready (Click to speak)</span>
                <div class="vu-bar"><div class="vu-level" id="qaVuLevel"></div></div>
              </div>
            </div>
          </div>

          <div class="qa-nav-buttons">
            <button class="btn btn-outline" id="btnPrevQ" onclick="prevQuestion()" disabled>⬅️ Previous</button>
            <div style="display:flex; gap:10px;">
              <button class="btn btn-outline" onclick="skipQuestion()">Skip</button>
              <button class="btn btn-primary" id="btnNextQ" onclick="nextQuestion()">Save & Next ➡️</button>
              <button class="btn btn-gold" onclick="switchStage(2)">Proceed to FORM-IF1 📄</button>
            </div>
          </div>
        </div>

        <!-- Bulk Narration View -->
        <div id="qaBulkView" style="display:none;">
          <div class="question-box">
            <div class="question-title">FREE NARRATION INTAKE</div>
            <div class="question-text">Narrate full complaint in Marathi, Hindi, or English</div>
            <div class="question-subtext">The multilingual extraction engine will auto-fill FORM-IF1 fields and match sections.</div>
          </div>
          <textarea class="answer-textarea" id="bulkNarrationText" style="height:180px;" placeholder="माझे नाव अमोल तायडे आहे. काल रात्री ९ वाजता सदर पोलीस स्टेशन हद्दीत दोन अज्ञात इसमांनी माझी सोन्याची चेन हिसकावली..."></textarea>
          <div style="display:flex; justify-content:space-between; align-items:center; margin-top:16px;">
            <div style="display:flex; align-items:center; gap:12px;">
              <button class="btn btn-primary" id="btnBulkMic" onclick="toggleMic()">🎙️ Start Speaking</button>
              <span id="bulkMicStatus" style="font-size:13px; font-weight:600; color:#64748B;">Status: Idle (Click to start)</span>
            </div>
            <button class="btn btn-gold" onclick="processBulkAndAdvance()">Extract Fields & Proceed ➡️</button>
          </div>
        </div>

      </div>
    </section>

    <!-- ========================================================================= -->
    <!-- STAGE 2: FIR FORM (OFFICIAL FORM-IF1) -->
    <!-- ========================================================================= -->
    <section class="stage-view" id="stage-2">
      <div class="fir-document" id="firFormPrintable">
        <div class="fir-doc-header">
          <h2>GOVERNMENT OF MAHARASHTRA / STATE POLICE</h2>
          <h3>INTEGRATED FORM (FORM-IF1)</h3>
          <p>FIRST INFORMATION REPORT (Under Section 173 of Bharatiya Nagarik Suraksha Sanhita, 2023)</p>
        </div>

        <!-- Item 1: District & PS -->
        <div class="doc-item">
          <div><span class="doc-item-num">1.</span><span class="doc-item-label">District, Police Station, Year & FIR No.</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell"><span class="lbl">District:</span><input class="doc-input" id="f_district" value="" placeholder="e.g. नागपूर"></div>
            <div class="doc-field-cell"><span class="lbl">P.S.:</span><input class="doc-input" id="f_policeStation" value="" placeholder="e.g. सदर Police Station"></div>
            <div class="doc-field-cell"><span class="lbl">Year:</span><input class="doc-input" id="f_year" value="2026"></div>
            <div class="doc-field-cell"><span class="lbl">FIR No.:</span><input class="doc-input" id="f_firNo" value="" placeholder="Auto / Serial"></div>
            <div class="doc-field-cell"><span class="lbl">Date & Time:</span><input class="doc-input" id="f_firDateTime" value="" placeholder="DD/MM/YYYY HH:MM"></div>
          </div>
        </div>

        <!-- Item 2: Act & Sections -->
        <div class="doc-item">
          <div><span class="doc-item-num">2.</span><span class="doc-item-label">Acts & Sections (BNS 2023 / Special Acts):</span></div>
          <div class="doc-grid-row" style="grid-template-columns: 2fr 1fr;">
            <div class="doc-field-cell"><input class="doc-input" id="f_actAndSections" value="" placeholder="e.g. BNS 2023 304, BNS 2023 303(2)"></div>
            <div class="doc-field-cell"><button class="btn btn-outline" style="padding:4px 12px; font-size:12px;" onclick="switchStage(3)">⚙️ Edit in Section Engine</button></div>
          </div>
        </div>

        <!-- Item 3: Occurrence of Offence -->
        <div class="doc-item">
          <div><span class="doc-item-num">3.</span><span class="doc-item-label">(a) Occurrence of Offence / (b) Information Received at P.S.:</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell"><span class="lbl">Date of Occurrence:</span><input class="doc-input" id="f_dateOfOccurrence" value="" placeholder="DD/MM/YYYY"></div>
            <div class="doc-field-cell"><span class="lbl">Time:</span><input class="doc-input" id="f_timeOfOccurrence" value="" placeholder="e.g. 21:00 hrs"></div>
            <div class="doc-field-cell"><span class="lbl">Info Received at PS:</span><input class="doc-input" id="f_infoReceivedTime" value="" placeholder="DD/MM/YYYY HH:MM"></div>
            <div class="doc-field-cell"><span class="lbl">GD Entry No.:</span><input class="doc-input" id="f_gdEntryNo" value="" placeholder="GD Entry No"></div>
          </div>
        </div>

        <!-- Item 4: Type of Information -->
        <div class="doc-item">
          <div><span class="doc-item-num">4.</span><span class="doc-item-label">Type of Information:</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell"><input class="doc-input" id="f_typeOfInformation" value="Oral / Electronically Recorded (Voice-to-FIR Section 173 BNSS)"></div>
          </div>
        </div>

        <!-- Item 5: Place of Occurrence -->
        <div class="doc-item">
          <div><span class="doc-item-num">5.</span><span class="doc-item-label">Place of Occurrence:</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell" style="grid-column: span 2;"><span class="lbl">Address:</span><input class="doc-input" id="f_placeOfOccurrence" value="" placeholder="Detailed incident location"></div>
            <div class="doc-field-cell"><span class="lbl">Distance/Direction from P.S.:</span><input class="doc-input" id="f_distanceFromPS" value="" placeholder="e.g. 1.5 KM East"></div>
            <div class="doc-field-cell"><span class="lbl">Beat No.:</span><input class="doc-input" id="f_beatNo" value="" placeholder="Beat No."></div>
          </div>
        </div>

        <!-- Item 6: Complainant / Informant -->
        <div class="doc-item">
          <div><span class="doc-item-num">6.</span><span class="doc-item-label">Complainant / Informant Particulars:</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell"><span class="lbl">Name:</span><input class="doc-input" id="f_complainantName" value="" placeholder="Full Name"></div>
            <div class="doc-field-cell"><span class="lbl">Gender:</span><input class="doc-input" id="f_gender" value="" placeholder="Male / Female"></div>
            <div class="doc-field-cell"><span class="lbl">Father's/Husband's Name:</span><input class="doc-input" id="f_fatherOrHusbandName" value="" placeholder="Father / Husband"></div>
            <div class="doc-field-cell"><span class="lbl">Age / DOB:</span><input class="doc-input" id="f_dobOrAge" value="" placeholder="e.g. 32 Years"></div>
            <div class="doc-field-cell"><span class="lbl">Nationality:</span><input class="doc-input" id="f_nationality" value="Indian"></div>
            <div class="doc-field-cell"><span class="lbl">UID (Aadhaar):</span><input class="doc-input" id="f_uidNo" value="" placeholder="12 digit Aadhaar"></div>
            <div class="doc-field-cell"><span class="lbl">Occupation:</span><input class="doc-input" id="f_occupation" value="" placeholder="Occupation"></div>
            <div class="doc-field-cell"><span class="lbl">Mobile No.:</span><input class="doc-input" id="f_phone" value="" placeholder="10-digit Phone"></div>
            <div class="doc-field-cell" style="grid-column: span 2;"><span class="lbl">Address:</span><input class="doc-input" id="f_address" value="" placeholder="Residential Address"></div>
          </div>
        </div>

        <!-- Item 7: Accused -->
        <div class="doc-item">
          <div><span class="doc-item-num">7.</span><span class="doc-item-label">Details of Known / Suspected / Unknown Accused with Full Particulars:</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell"><span class="lbl">Accused Name:</span><input class="doc-input" id="f_accusedName" value="" placeholder="Known / Unknown"></div>
            <div class="doc-field-cell" style="grid-column: span 2;"><span class="lbl">Details / Description:</span><input class="doc-input" id="f_accusedDetails" value="" placeholder="Vehicle, physical features, weapons"></div>
          </div>
        </div>

        <!-- Item 8: Delay in reporting -->
        <div class="doc-item">
          <div><span class="doc-item-num">8.</span><span class="doc-item-label">Reasons for delay in reporting by the complainant / informant:</span></div>
          <input class="doc-input" id="f_delayReasons" value="" placeholder="Reasons if any, or None">
        </div>

        <!-- Item 9 & 10: Stolen Properties & Value -->
        <div class="doc-item">
          <div><span class="doc-item-num">9 & 10.</span><span class="doc-item-label">Particulars of Properties Stolen / Involved & Total Value:</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell" style="grid-column: span 2;"><span class="lbl">Description:</span><input class="doc-input" id="f_stolenProperties" value="" placeholder="Stolen items description"></div>
            <div class="doc-field-cell"><span class="lbl">Total Estimated Value:</span><input class="doc-input" id="f_totalValue" value="" placeholder="Rs. Value"></div>
          </div>
        </div>

        <!-- Item 11: Inquest -->
        <div class="doc-item">
          <div><span class="doc-item-num">11.</span><span class="doc-item-label">Inquest Report / U.D. Case No. (if any):</span></div>
          <input class="doc-input" id="f_inquestCaseNo" value="" placeholder="N/A or Inquest No.">
        </div>

        <!-- Item 12: First Information Contents -->
        <div class="doc-item">
          <div><span class="doc-item-num">12.</span><span class="doc-item-label">First Information Contents (तक्रारदाराचे संपूर्ण कथन / जबानी):</span></div>
          <textarea class="doc-input" id="f_firContents" style="height:110px;" placeholder="Full transcribed statement..."></textarea>
        </div>

        <!-- Item 13: Action Taken -->
        <div class="doc-item">
          <div><span class="doc-item-num">13.</span><span class="doc-item-label">Action Taken / Investigating Officer Assigned:</span></div>
          <div class="doc-grid-row">
            <div class="doc-field-cell" style="grid-column: span 2;"><span class="lbl">Action:</span><input class="doc-input" id="f_actionTaken" value="Registered case and took up investigation under Section 173 BNSS"></div>
            <div class="doc-field-cell"><span class="lbl">I.O. Name:</span><input class="doc-input" id="f_ioName" value="" placeholder="Investigating Officer Name"></div>
            <div class="doc-field-cell"><span class="lbl">Rank & Belt No.:</span><input class="doc-input" id="f_ioRank" value="" placeholder="PSI / PI, Belt No."></div>
          </div>
        </div>

        <!-- Item 14 & 15: Signatures -->
        <div class="doc-item" style="border-bottom:none;">
          <div class="doc-grid-row" style="margin-top:20px; text-align:center;">
            <div>
              <div style="height:40px;"></div>
              <p style="font-weight:700; font-size:13px;">तक्रारदाराची स्वाक्षरी / अंगठा<br/>(Signature / Thumb Impression of Complainant)</p>
            </div>
            <div>
              <div style="height:40px;"></div>
              <p style="font-weight:700; font-size:13px;">पोलीस ठाणे अंमलदार<br/>(Officer-in-Charge, Police Station)</p>
            </div>
          </div>
        </div>

      </div>

      <div class="qa-nav-buttons" style="margin-top:20px;">
        <button class="btn btn-outline" onclick="switchStage(1)">⬅️ Back to Q&A</button>
        <div style="display:flex; gap:10px;">
          <button class="btn-sync-pms" onclick="syncWithPMSPortal()">⚡ Sync to PMS Website</button>
          <button class="btn btn-primary" onclick="switchStage(3)">Verify BNS Sections ⚖️</button>
          <button class="btn btn-gold" onclick="switchStage(4)">Proceed to Investigation 🔍</button>
        </div>
      </div>
    </section>

    <!-- ========================================================================= -->
    <!-- STAGE 3: SECTION SUGGESTION (BNS 2023 LEGAL ENGINE) -->
    <!-- ========================================================================= -->
    <section class="stage-view" id="stage-3">
      <div style="background:white; border-radius:12px; padding:24px; border:1px solid var(--border); box-shadow:0 4px 14px rgba(0,0,0,0.06);">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; border-bottom:2px solid #F1F5F9; padding-bottom:12px;">
          <div>
            <h2 style="font-size:18px; color:var(--navy); font-weight:800;">BNS 2023 & Statutory Recommendation Engine</h2>
            <p style="font-size:13px; color:var(--text-muted);">Smart statutory evaluation based on criminal facts, severity, and trigger rationale.</p>
          </div>
          <div style="display:flex; gap:10px;">
            <button class="btn btn-primary" onclick="refreshSuggestions()">⚡ Re-Analyze Transcript</button>
            <button class="btn-sync-pms" onclick="syncWithPMSPortal()">⚡ Sync to PMS Website</button>
          </div>
        </div>

        <h3 style="font-size:14px; font-weight:700; color:#334155; margin-bottom:12px;">ACTIVE SECTIONS INCLUDED IN FIR:</h3>
        <div class="section-cards-grid" id="suggestedCardsContainer">
          <div style="color:#64748B; padding:14px;">No sections added yet. Narrate incident facts in Stage 1 or search below.</div>
        </div>

        <!-- Legal Catalog Search -->
        <div class="law-search-box">
          <h3 style="font-size:14px; font-weight:700; color:var(--navy);">🔍 Search & Add Sections from Database (BNS 2023, Maharashtra Police Act, MV Act)</h3>
          <div class="search-input-wrap">
            <input type="text" class="search-input" id="lawSearchQuery" placeholder="Search by section number or keyword (e.g. 304, theft, दंगल, 110, helmet)..." oninput="searchLaws(this.value)">
          </div>
          <div id="searchResultsList" style="margin-top:14px; display:flex; flex-direction:column; gap:10px;"></div>
        </div>

        <div class="qa-nav-buttons">
          <button class="btn btn-outline" onclick="switchStage(2)">⬅️ Back to Form</button>
          <div style="display:flex; gap:10px;">
            <button class="btn-sync-pms" onclick="syncWithPMSPortal()">⚡ Sync to PMS Website</button>
            <button class="btn btn-gold" onclick="switchStage(4)">Proceed to Investigation 🔍</button>
          </div>
        </div>
      </div>
    </section>

    <!-- ========================================================================= -->
    <!-- STAGE 4: INVESTIGATION (IO DOCKET & CHECKLIST) -->
    <!-- ========================================================================= -->
    <section class="stage-view" id="stage-4">
      <div style="background:white; border-radius:12px; padding:24px; border:1px solid var(--border); box-shadow:0 4px 14px rgba(0,0,0,0.06);">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px; border-bottom:2px solid #F1F5F9; padding-bottom:12px;">
          <div>
            <h2 style="font-size:18px; color:var(--navy); font-weight:800;">Investigation Docket (तपास व प्राथमिक कार्यवाही)</h2>
            <p style="font-size:13px; color:var(--text-muted);">Section 173(3) BNSS Evidence collection protocol & Investigating Officer assignment.</p>
          </div>
          <div style="display:flex; gap:10px;">
            <button class="btn btn-primary" onclick="window.print()">🖨️ Print FIR Docket (PDF)</button>
            <button class="btn-sync-pms" onclick="syncWithPMSPortal()">⚡ Push Docket to PMS Website</button>
            <button class="btn btn-gold" onclick="exportJSON()">📥 Export CCTNS / PMS JSON</button>
          </div>
        </div>

        <div class="investigation-grid">
          <!-- Left: IO Assignment -->
          <div class="inv-card">
            <h3>👮 Investigating Officer (I.O.) Assignment</h3>
            <div style="display:flex; flex-direction:column; gap:10px;">
              <div>
                <label style="font-size:12px; font-weight:600; color:#64748B;">I.O. Name (तपास अधिकारी):</label>
                <input class="doc-input" id="inv_ioName" value="" placeholder="I.O. Full Name">
              </div>
              <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
                <div>
                  <label style="font-size:12px; font-weight:600; color:#64748B;">Rank:</label>
                  <select class="doc-input" id="inv_ioRank">
                    <option selected>PSI (Police Sub-Inspector)</option>
                    <option>PI (Police Inspector)</option>
                    <option>API (Asst. Police Inspector)</option>
                    <option>ASI (Asst. Sub-Inspector)</option>
                  </select>
                </div>
                <div>
                  <label style="font-size:12px; font-weight:600; color:#64748B;">Belt / Billa No.:</label>
                  <input class="doc-input" id="inv_ioBelt" value="" placeholder="Belt No.">
                </div>
              </div>
              <div>
                <label style="font-size:12px; font-weight:600; color:#64748B;">Mobile Number:</label>
                <input class="doc-input" id="inv_ioPhone" value="" placeholder="10-digit Phone">
              </div>
              <div>
                <label style="font-size:12px; font-weight:600; color:#64748B;">Initial Leads / Direction:</label>
                <textarea class="doc-input" id="inv_leads" style="height:70px;" placeholder="Preliminary investigation leads..."></textarea>
              </div>
            </div>
          </div>

          <!-- Right: Evidence Checklist -->
          <div class="inv-card">
            <h3>📋 Section 173(3) BNSS Evidence Checklist</h3>
            <div class="checklist-item">
              <input type="checkbox" checked id="chk1">
              <label for="chk1"><strong>Crime Scene Inspection:</strong> Visit place of occurrence immediately (घटनास्थळ पाहणी)</label>
            </div>
            <div class="checklist-item">
              <input type="checkbox" checked id="chk2">
              <label for="chk2"><strong>Spot Panchanama & Site Sketch:</strong> 2 Panchas presence (घटनास्थळ पंचनामा व नकाशा)</label>
            </div>
            <div class="checklist-item">
              <input type="checkbox" checked id="chk3">
              <label for="chk3"><strong>CCTV Footage Seizure:</strong> Obtain DVR and hash certificate (CCTV फुटेज जप्त करणे)</label>
            </div>
            <div class="checklist-item">
              <input type="checkbox" id="chk4">
              <label for="chk4"><strong>Tower Dump / CDR:</strong> Mobile tower records around time of crime</label>
            </div>
            <div class="checklist-item">
              <input type="checkbox" checked id="chk5">
              <label for="chk5"><strong>Witness Statements:</strong> Record statements u/s 180 BNSS (साक्षीदारांचे जबाब)</label>
            </div>
            <div class="checklist-item">
              <input type="checkbox" id="chk6">
              <label for="chk6"><strong>Property Seizure Memo:</strong> Seizure of recovered property (मुद्देमाल जप्ती पंचनामा)</label>
            </div>
            <div class="checklist-item">
              <input type="checkbox" id="chk7">
              <label for="chk7"><strong>Medical / MLC:</strong> Requisition injury certificate if hurt caused</label>
            </div>
          </div>
        </div>

        <div style="background:#F8FAFC; border:1px solid #E2E8F0; padding:16px; border-radius:8px; display:flex; justify-content:space-between; align-items:center;">
          <div>
            <span style="font-weight:700; color:var(--navy);">Section 173(2) BNSS Free Copy:</span>
            <span style="font-size:13px; color:#475569; margin-left:8px;">A free copy of this First Information Report must be given to the informant immediately.</span>
          </div>
          <button class="btn btn-outline" onclick="alert('Digital FIR receipt sent to Complainant mobile via SMS/WhatsApp')">📲 Send Copy to Informant</button>
        </div>

        <div class="qa-nav-buttons">
          <button class="btn btn-outline" onclick="switchStage(3)">⬅️ Back to Sections</button>
          <button class="btn btn-primary" onclick="window.print()">🖨️ Print Complete FIR Docket</button>
        </div>
      </div>
    </section>

  </main>

  <!-- ========================================================================= -->
  <!-- LEGAL GLOSSARY & FIR DICTIONARY MODAL -->
  <!-- ========================================================================= -->
  <div class="modal-overlay" id="glossaryModal" onclick="if(event.target===this) closeGlossaryModal()">
    <div class="modal-card">
      <div class="modal-header">
        <h3>📖 Legal Terms & FIR Dictionary (कायदेशीर संज्ञा व शब्दकोश)</h3>
        <button class="modal-close" onclick="closeGlossaryModal()" title="Close">✕</button>
      </div>
      <div class="modal-toolbar">
        <input type="text" id="glossarySearchInput" class="modal-search-input" placeholder="🔍 Search legal terms (e.g. Chargesheet, Police Custody, Bail, Arson, Remand, Mens Rea)..." oninput="debounceGlossarySearch()">
        <select id="glossaryCategorySelect" class="modal-cat-select" onchange="searchGlossaryTerms()">
          <option value="all">📂 All Categories</option>
        </select>
        <span id="glossaryCountBadge" style="font-size: 13px; font-weight: 700; color: #64748B;">Showing 0 terms</span>
      </div>
      <div class="modal-body">
        <div class="glossary-grid" id="glossaryGrid">
          <!-- Populated dynamically via JS -->
        </div>
      </div>
    </div>
  </div>

  <!-- ========================================================================= -->
  <!-- JAVASCRIPT LOGIC -->
  <!-- ========================================================================= -->
  <script>

    let currentStage = 1;
    let currentQIndex = 0;
    let questions = [];
    let isRecording = false;
    let activeSections = [];

    // Audio Capture State
    let audioContext = null;
    let mediaStream = null;
    let processorNode = null;
    let recordedPcmChunks = [];
    let nativeRecognizer = null;
    let websocket = null;

    // Initialize
    window.addEventListener('DOMContentLoaded', async () => {
      await loadQuestions();
      updateQADisplay();
      renderSuggestedCards();
      loadGlossaryCategories();
      setupFieldValidators();
      triggerAllFieldValidations();
    });

    // =========================================================================
    // FIELD VALIDATION ENGINE (NON-MANDATORY / REAL-TIME FORMAT ENFORCEMENT)
    // =========================================================================

    function setValidationFeedback(inputEl, isValid, message) {
      if (!inputEl) return true;
      let hint = document.getElementById('hint_' + inputEl.id);
      if (!hint) {
        hint = document.createElement('div');
        hint.id = 'hint_' + inputEl.id;
        hint.className = 'field-hint';
        inputEl.parentNode.appendChild(hint);
      }

      const val = (inputEl.value || '').trim();
      if (val === '') {
        inputEl.classList.remove('input-invalid');
        inputEl.classList.remove('input-valid');
        hint.className = 'field-hint';
        hint.textContent = '';
        return true;
      }

      if (isValid) {
        inputEl.classList.remove('input-invalid');
        inputEl.classList.add('input-valid');
        hint.className = 'field-hint success';
        hint.textContent = message || '✓ Valid format';
        return true;
      } else {
        inputEl.classList.add('input-invalid');
        inputEl.classList.remove('input-valid');
        hint.className = 'field-hint error';
        hint.textContent = message || '⚠️ Invalid format';
        return false;
      }
    }

    function validatePhone(inputEl) {
      if (!inputEl) return true;
      const cleaned = inputEl.value.replace(/[^0-9]/g, '').slice(0, 10);
      if (inputEl.value !== cleaned) inputEl.value = cleaned;
      const val = inputEl.value.trim();
      if (val === '') return setValidationFeedback(inputEl, true, '');
      if (val.length === 10) {
        if (/^[6-9]/.test(val)) {
          return setValidationFeedback(inputEl, true, '✓ Valid 10-digit mobile number');
        } else {
          return setValidationFeedback(inputEl, true, '✓ 10-digit number entered (Indian mobiles typically start 6-9)');
        }
      } else {
        return setValidationFeedback(inputEl, false, '⚠️ Phone must be exactly 10 digits (' + val.length + '/10 digits)');
      }
    }

    function validateDate(inputEl, autoFormat) {
      if (!inputEl) return true;
      let val = inputEl.value.trim();
      if (val === '') return setValidationFeedback(inputEl, true, '');

      if (autoFormat && !val.includes('/') && /^[0-9]{8}$/.test(val)) {
        val = val.slice(0, 2) + '/' + val.slice(2, 4) + '/' + val.slice(4, 8);
        inputEl.value = val;
      }

      const parts = val.split('/');
      if (parts.length !== 3 || !/^[0-9]{1,2}$/.test(parts[0]) || !/^[0-9]{1,2}$/.test(parts[1]) || !/^[0-9]{4}$/.test(parts[2])) {
        return setValidationFeedback(inputEl, false, '⚠️ Format must be DD/MM/YYYY (e.g. 12/09/2026)');
      }

      const day = parseInt(parts[0], 10);
      const month = parseInt(parts[1], 10);
      const year = parseInt(parts[2], 10);

      if (month < 1 || month > 12) {
        return setValidationFeedback(inputEl, false, '⚠️ Invalid month (must be 01 - 12)');
      }

      const daysInMonth = new Date(year, month, 0).getDate();
      if (day < 1 || day > daysInMonth) {
        return setValidationFeedback(inputEl, false, '⚠️ Invalid day (' + day + ' not in month ' + month + ')');
      }

      if (year < 1900 || year > 2100) {
        return setValidationFeedback(inputEl, false, '⚠️ Year must be between 1900 and 2100');
      }

      if (autoFormat && (parts[0].length !== 2 || parts[1].length !== 2)) {
        inputEl.value = String(day).padStart(2, '0') + '/' + String(month).padStart(2, '0') + '/' + year;
      }

      return setValidationFeedback(inputEl, true, '✓ Valid Date (DD/MM/YYYY)');
    }

    function validateTime(inputEl, autoFormat) {
      if (!inputEl) return true;
      let val = inputEl.value.trim();
      if (val === '') return setValidationFeedback(inputEl, true, '');

      if (autoFormat && !val.includes(':') && /^[0-9]{4}$/.test(val)) {
        val = val.slice(0, 2) + ':' + val.slice(2, 4) + ' hrs';
        inputEl.value = val;
      }

      const cleanVal = val.toLowerCase().replace('hrs', '').trim();
      const parts = cleanVal.split(':');
      if (parts.length !== 2 || !/^[0-9]{1,2}$/.test(parts[0]) || !/^[0-9]{2}$/.test(parts[1])) {
        return setValidationFeedback(inputEl, false, '⚠️ Format: HH:MM or HH:MM hrs (e.g. 21:00 hrs)');
      }

      const hour = parseInt(parts[0], 10);
      const min = parseInt(parts[1], 10);

      if (hour < 0 || hour > 23) {
        return setValidationFeedback(inputEl, false, '⚠️ Invalid hour: ' + hour + ' (must be 00 - 23)');
      }
      if (min < 0 || min > 59) {
        return setValidationFeedback(inputEl, false, '⚠️ Invalid minutes: ' + min + ' (must be 00 - 59)');
      }

      return setValidationFeedback(inputEl, true, '✓ Valid 24-hr Time');
    }

    function validateDateTime(inputEl) {
      if (!inputEl) return true;
      const val = inputEl.value.trim();
      if (val === '') return setValidationFeedback(inputEl, true, '');

      const spaceIdx = val.indexOf(' ');
      if (spaceIdx === -1) {
        return setValidationFeedback(inputEl, false, '⚠️ Format: DD/MM/YYYY HH:MM (e.g. 12/09/2026 21:00)');
      }

      const datePart = val.slice(0, spaceIdx).trim();
      const timePart = val.slice(spaceIdx).trim();

      const dParts = datePart.split('/');
      if (dParts.length !== 3 || !/^[0-9]{1,2}$/.test(dParts[0]) || !/^[0-9]{1,2}$/.test(dParts[1]) || !/^[0-9]{4}$/.test(dParts[2])) {
        return setValidationFeedback(inputEl, false, '⚠️ Format: DD/MM/YYYY HH:MM (e.g. 12/09/2026 21:00)');
      }

      const day = parseInt(dParts[0], 10);
      const month = parseInt(dParts[1], 10);
      const year = parseInt(dParts[2], 10);
      if (month < 1 || month > 12) return setValidationFeedback(inputEl, false, '⚠️ Invalid month (01 - 12)');
      const daysInMonth = new Date(year, month, 0).getDate();
      if (day < 1 || day > daysInMonth) return setValidationFeedback(inputEl, false, '⚠️ Invalid day in date part');

      const cleanTime = timePart.toLowerCase().replace('hrs', '').trim();
      const tParts = cleanTime.split(':');
      if (tParts.length !== 2 || !/^[0-9]{1,2}$/.test(tParts[0]) || !/^[0-9]{2}$/.test(tParts[1])) {
        return setValidationFeedback(inputEl, false, '⚠️ Format: DD/MM/YYYY HH:MM (e.g. 12/09/2026 21:00)');
      }

      const hour = parseInt(tParts[0], 10);
      const min = parseInt(tParts[1], 10);
      if (hour < 0 || hour > 23 || min < 0 || min > 59) {
        return setValidationFeedback(inputEl, false, '⚠️ Invalid time (00:00 - 23:59)');
      }

      return setValidationFeedback(inputEl, true, '✓ Valid Date & Time');
    }

    function validateYear(inputEl) {
      if (!inputEl) return true;
      const cleaned = inputEl.value.replace(/[^0-9]/g, '').slice(0, 4);
      if (inputEl.value !== cleaned) inputEl.value = cleaned;
      const val = inputEl.value.trim();
      if (val === '') return setValidationFeedback(inputEl, true, '');

      if (/^[0-9]{4}$/.test(val)) {
        const y = parseInt(val, 10);
        if (y >= 1900 && y <= 2100) {
          return setValidationFeedback(inputEl, true, '✓ Valid Year');
        }
      }
      return setValidationFeedback(inputEl, false, '⚠️ Must be 4-digit year (e.g. 2026)');
    }

    function validateUid(inputEl) {
      if (!inputEl) return true;
      const cleaned = inputEl.value.replace(/[^0-9]/g, '').slice(0, 12);
      if (inputEl.value !== cleaned) inputEl.value = cleaned;
      const val = inputEl.value.trim();
      if (val === '') return setValidationFeedback(inputEl, true, '');

      if (val.length === 12) {
        return setValidationFeedback(inputEl, true, '✓ Valid 12-digit Aadhaar UID');
      } else {
        return setValidationFeedback(inputEl, false, '⚠️ Aadhaar must be 12 digits (' + val.length + '/12)');
      }
    }

    function validateTotalValue(inputEl) {
      if (!inputEl) return true;
      const cleaned = inputEl.value.replace(/[^0-9.,]/g, '');
      if (inputEl.value !== cleaned) inputEl.value = cleaned;
      const val = inputEl.value.trim();
      if (val === '') return setValidationFeedback(inputEl, true, '');
      return setValidationFeedback(inputEl, true, '✓ Valid Amount (₹)');
    }

    function setupFieldValidators() {
      const phoneFields = ['f_phone', 'inv_ioPhone'];
      phoneFields.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
          el.addEventListener('input', () => validatePhone(el));
          el.addEventListener('blur', () => validatePhone(el));
        }
      });

      const dateEl = document.getElementById('f_dateOfOccurrence');
      if (dateEl) {
        dateEl.addEventListener('input', () => validateDate(dateEl, false));
        dateEl.addEventListener('blur', () => validateDate(dateEl, true));
      }

      const timeEl = document.getElementById('f_timeOfOccurrence');
      if (timeEl) {
        timeEl.addEventListener('input', () => validateTime(timeEl, false));
        timeEl.addEventListener('blur', () => validateTime(timeEl, true));
      }

      const dtFields = ['f_firDateTime', 'f_infoReceivedTime'];
      dtFields.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
          el.addEventListener('input', () => validateDateTime(el));
          el.addEventListener('blur', () => validateDateTime(el));
        }
      });

      const yearEl = document.getElementById('f_year');
      if (yearEl) {
        yearEl.addEventListener('input', () => validateYear(yearEl));
        yearEl.addEventListener('blur', () => validateYear(yearEl));
      }

      const uidEl = document.getElementById('f_uidNo');
      if (uidEl) {
        uidEl.addEventListener('input', () => validateUid(uidEl));
        uidEl.addEventListener('blur', () => validateUid(uidEl));
      }

      const valEl = document.getElementById('f_totalValue');
      if (valEl) {
        valEl.addEventListener('input', () => validateTotalValue(valEl));
        valEl.addEventListener('blur', () => validateTotalValue(valEl));
      }
    }

    function triggerAllFieldValidations() {
      const p1 = document.getElementById('f_phone'); if (p1) validatePhone(p1);
      const p2 = document.getElementById('inv_ioPhone'); if (p2) validatePhone(p2);
      const dt = document.getElementById('f_dateOfOccurrence'); if (dt) validateDate(dt, true);
      const tm = document.getElementById('f_timeOfOccurrence'); if (tm) validateTime(tm, true);
      const fdt = document.getElementById('f_firDateTime'); if (fdt) validateDateTime(fdt);
      const inf = document.getElementById('f_infoReceivedTime'); if (inf) validateDateTime(inf);
      const yr = document.getElementById('f_year'); if (yr) validateYear(yr);
      const uid = document.getElementById('f_uidNo'); if (uid) validateUid(uid);
      const val = document.getElementById('f_totalValue'); if (val) validateTotalValue(val);
    }

    async function loadQuestions() {
      try {
        const res = await fetch('/api/qa_prompts');
        questions = await res.json();
      } catch (e) {
        console.error('Error loading questions:', e);
      }
    }

    // =========================================================================
    // LEGAL GLOSSARY & FIR DICTIONARY
    // =========================================================================
    let glossaryDebounceTimer = null;

    async function openGlossaryModal() {
      document.getElementById('glossaryModal').classList.add('open');
      searchGlossaryTerms();
    }

    function closeGlossaryModal() {
      document.getElementById('glossaryModal').classList.remove('open');
    }

    async function loadGlossaryCategories() {
      try {
        const res = await fetch('/api/glossary_categories');
        const categories = await res.json();
        const sel = document.getElementById('glossaryCategorySelect');
        categories.forEach(cat => {
          const opt = document.createElement('option');
          opt.value = cat;
          opt.innerText = '📁 ' + cat;
          sel.appendChild(opt);
        });
      } catch (e) {
        console.error('Error loading glossary categories:', e);
      }
    }

    function debounceGlossarySearch() {
      clearTimeout(glossaryDebounceTimer);
      glossaryDebounceTimer = setTimeout(searchGlossaryTerms, 250);
    }

    async function searchGlossaryTerms() {
      const q = document.getElementById('glossarySearchInput').value.trim();
      const cat = document.getElementById('glossaryCategorySelect').value;
      const grid = document.getElementById('glossaryGrid');
      const countBadge = document.getElementById('glossaryCountBadge');

      try {
        const res = await fetch(`/api/glossary?q=${encodeURIComponent(q)}&category=${encodeURIComponent(cat)}&limit=100`);
        const items = await res.json();
        countBadge.innerText = `Showing ${items.length} terms`;

        if (!items || items.length === 0) {
          grid.innerHTML = '<div style="grid-column: 1/-1; text-align:center; padding: 40px; color: #64748B;">No matching legal terms found. Try another search query.</div>';
          return;
        }

        grid.innerHTML = items.map(item => `
          <div class="glossary-card">
            <div class="glossary-card-title">${escapeHtml(item.term)}</div>
            <div class="glossary-subtitles">
              ${escapeHtml(item.term_mr || '')} | ${escapeHtml(item.term_hi || '')}
            </div>
            <div class="glossary-badges">
              <span class="glossary-badge-cat">${escapeHtml(item.category || 'General')}</span>
              ${item.statute_ref ? `<span class="glossary-badge-statute">⚖️ ${escapeHtml(item.statute_ref)}</span>` : ''}
            </div>
            <div class="glossary-def">${escapeHtml(item.definition || '')}</div>
            ${item.practical_note ? `
              <div class="glossary-note">
                <strong>📌 FIR / Police Note:</strong> ${escapeHtml(item.practical_note)}
              </div>
            ` : ''}
          </div>
        `).join('');
      } catch (e) {
        console.error('Error searching glossary:', e);
      }
    }

    function escapeHtml(str) {
      if (!str) return '';
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }


    function changeEngine(engine) {
      stopRecording();
      console.log('Active STT Engine:', engine);
    }

    function changeLanguage(lang) {
      stopRecording();
      updateQADisplay();
    }

    function switchStage(stageNum) {
      stopRecording(); // ALWAYS stop mic on stage switch
      currentStage = stageNum;
      document.querySelectorAll('.step-item').forEach((el, idx) => {
        el.classList.toggle('active', (idx + 1) === stageNum);
      });
      document.querySelectorAll('.stage-view').forEach((el, idx) => {
        el.classList.toggle('active', (idx + 1) === stageNum);
      });
      window.scrollTo({ top: 0, behavior: 'smooth' });

      if (stageNum === 2 || stageNum === 4) {
        triggerAllFieldValidations();
      }

      if (stageNum === 3) {
        renderSuggestedCards();
      }
    }

    function setQAMode(mode) {
      stopRecording();
      document.getElementById('btnModeQA').classList.toggle('active', mode === 'wizard');
      document.getElementById('btnModeBulk').classList.toggle('active', mode === 'bulk');
      document.getElementById('qaWizardView').style.display = (mode === 'wizard') ? 'block' : 'none';
      document.getElementById('qaBulkView').style.display = (mode === 'bulk') ? 'block' : 'none';
    }

    function selectGender(val) {
      document.getElementById('qaCurrentAnswer').value = val;
      const fGender = document.getElementById('f_gender');
      if (fGender) fGender.value = val;
      highlightSelectedGender(val);
    }

    function highlightSelectedGender(val) {
      const v = (val || '').toLowerCase();
      const bMale = document.getElementById('btnGenderMale');
      const bFemale = document.getElementById('btnGenderFemale');
      const bOther = document.getElementById('btnGenderOther');
      if (bMale) bMale.classList.toggle('selected', v.includes('male') && !v.includes('female'));
      if (bFemale) bFemale.classList.toggle('selected', v.includes('female'));
      if (bOther) bOther.classList.toggle('selected', v.includes('other') || v.includes('trans') || v.includes('इतर'));
    }

    function updateQADisplay() {
      if (!questions.length) return;
      const q = questions[currentQIndex];
      const lang = document.getElementById('appLang').value;

      document.getElementById('qaProgress').innerText = `Question ${currentQIndex + 1} of ${questions.length}`;
      document.getElementById('qaCategory').innerText = q.label;

      let promptText = q.prompt_mr;
      if (lang === 'hi') promptText = q.prompt_hi;
      else if (lang === 'en-in') promptText = q.prompt_en;

      document.getElementById('qaQuestionText').innerText = promptText;
      document.getElementById('qaCurrentAnswer').placeholder = q.placeholder;

      const targetId = 'f_' + q.target_field;
      const existingEl = document.getElementById(targetId);
      if (existingEl && existingEl.value) {
        document.getElementById('qaCurrentAnswer').value = existingEl.value;
      } else {
        document.getElementById('qaCurrentAnswer').value = '';
      }

      // Gender vs Voice Fields Toggle
      const micBox = document.getElementById('qaMicBox');
      const normBtn = document.getElementById('btnNormalizeField');
      const genderBox = document.getElementById('qaGenderChoiceContainer');
      const subtextEl = document.getElementById('qaSubtext');

      if (q.id === 'gender' || q.no_voice) {
        if (micBox) micBox.style.display = 'none';
        if (normBtn) normBtn.style.display = 'none';
        if (genderBox) genderBox.style.display = 'block';
        if (subtextEl) subtextEl.innerText = '👆 Voice recording disabled for Gender. Please click Male, Female, or Other below:';
        highlightSelectedGender(document.getElementById('qaCurrentAnswer').value);
      } else {
        if (micBox) micBox.style.display = 'flex';
        if (normBtn) normBtn.style.display = 'inline-block';
        if (genderBox) genderBox.style.display = 'none';
        if (subtextEl) subtextEl.innerText = 'Click the microphone to speak, or type directly. Mic is off until you click.';
      }

      document.getElementById('btnPrevQ').disabled = (currentQIndex === 0);
      document.getElementById('btnNextQ').innerText = (currentQIndex === questions.length - 1) ? 'Finish Intake ➡️' : 'Save & Next ➡️';
    }

    async function nextQuestion() {
      stopRecording();
      await saveCurrentQAnswer();
      if (currentQIndex < questions.length - 1) {
        currentQIndex++;
        updateQADisplay();
      } else {
        switchStage(2);
      }
    }

    async function prevQuestion() {
      stopRecording();
      await saveCurrentQAnswer();
      if (currentQIndex > 0) {
        currentQIndex--;
        updateQADisplay();
      }
    }

    function skipQuestion() {
      stopRecording();
      if (currentQIndex < questions.length - 1) {
        currentQIndex++;
        updateQADisplay();
      } else {
        switchStage(2);
      }
    }

    async function normalizeCurrentField() {
      const q = questions[currentQIndex];
      let val = document.getElementById('qaCurrentAnswer').value.trim();
      if (!val) return;
      try {
        const res = await fetch('/api/normalize', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: val, target_field: q.target_field })
        });
        const data = await res.json();
        if (data.normalized) {
          document.getElementById('qaCurrentAnswer').value = data.normalized;
        }
      } catch (e) {
        console.error('Normalization error:', e);
      }
    }

    async function saveCurrentQAnswer() {
      const q = questions[currentQIndex];
      let ans = document.getElementById('qaCurrentAnswer').value.trim();
      if (ans) {
        try {
          const res = await fetch('/api/normalize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: ans, target_field: q.target_field })
          });
          const data = await res.json();
          if (data.normalized) {
            ans = data.normalized;
            document.getElementById('qaCurrentAnswer').value = ans;
          }
        } catch (e) {
          console.error(e);
        }

        const targetId = 'f_' + q.target_field;
        const targetEl = document.getElementById(targetId);
        if (targetEl) {
          targetEl.value = ans;
        }

        if (q.id === 'addressAndPhone') {
          const phoneM = ans.match(/([6-9][0-9]{9})/);
          if (phoneM) {
            const phEl = document.getElementById('f_phone');
            if (phEl) {
              phEl.value = phoneM[1];
              validatePhone(phEl);
            }
          }
        }

        if (q.id === 'occurrenceDateTime') {
          const dateM = ans.match(/([0-9]{1,2}[\/\-\.][0-9]{1,2}[\/\-\.][0-9]{4})/);
          if (dateM) {
            const parts = dateM[1].split(/[\/\-\.]/);
            const d = parts[0].padStart(2, '0');
            const m = parts[1].padStart(2, '0');
            const y = parts[2];
            const dtEl = document.getElementById('f_dateOfOccurrence');
            if (dtEl) {
              dtEl.value = d + '/' + m + '/' + y;
              validateDate(dtEl, true);
            }
          }
          const timeM = ans.match(/([0-2]?[0-9]:[0-5][0-9](?:\s*hrs)?)/i);
          if (timeM) {
            let tStr = timeM[1].trim();
            if (!tStr.toLowerCase().includes('hrs')) {
              tStr += ' hrs';
            }
            const tmEl = document.getElementById('f_timeOfOccurrence');
            if (tmEl) {
              tmEl.value = tStr;
              validateTime(tmEl, true);
            }
          }
        }

        if (q.id === 'gender') {
          const gEl = document.getElementById('f_gender');
          if (gEl) gEl.value = ans;
        }

        if (q.id === 'uidNo') {
          const uidEl = document.getElementById('f_uidNo');
          if (uidEl) {
            uidEl.value = ans.replace(/[^0-9]/g, '').slice(0, 12);
            validateUid(uidEl);
          }
        }

        if (q.id === 'stolenProperties') {
          const valM = ans.match(/([0-9]+(?:\.[0-9]+)?)/);
          if (valM) {
            const valEl = document.getElementById('f_totalValue');
            if (valEl && !valEl.value) {
              valEl.value = valM[1];
              validateTotalValue(valEl);
            }
          }
        }

        if (q.id === 'ioAssignment') {
          const ioEl = document.getElementById('f_ioName');
          if (ioEl) ioEl.value = ans;
          const invIoEl = document.getElementById('inv_ioName');
          if (invIoEl) invIoEl.value = ans;
        }

        if (q.id === 'accusedDetails') {
          const accNameEl = document.getElementById('f_accusedName');
          const accDetEl = document.getElementById('f_accusedDetails');
          if (accNameEl && !accNameEl.value) {
            accNameEl.value = (ans.toLowerCase().includes('अज्ञात') || ans.toLowerCase().includes('unknown')) ? 'Unknown (अज्ञात)' : ans;
          }
          if (accDetEl && !accDetEl.value) {
            accDetEl.value = ans;
          }
        }

        if (q.target_field === 'firContents' || q.target_field === 'stolenProperties') {
          analyzeTextForSections(ans);
        }
      }
    }

    function resetAllForm() {
      stopRecording();
      if (!confirm('Are you sure you want to start a New FIR and clear all entered details?')) {
        return;
      }

      currentQIndex = 0;
      document.getElementById('qaCurrentAnswer').value = '';
      document.getElementById('bulkNarrationText').value = '';

      const inputs = document.querySelectorAll('.fir-document input, .fir-document textarea');
      inputs.forEach(el => {
        if (el.id === 'f_year') {
          el.value = new Date().getFullYear();
        } else if (el.id === 'f_nationality') {
          el.value = 'Indian';
        } else if (el.id === 'f_typeOfInformation') {
          el.value = 'Oral / Electronically Recorded (Voice-to-FIR Section 173 BNSS)';
        } else if (el.id === 'f_actionTaken') {
          el.value = 'Registered case and took up investigation under Section 173 BNSS';
        } else {
          el.value = '';
        }
      });

      document.getElementById('inv_ioName').value = '';
      document.getElementById('inv_ioBelt').value = '';
      document.getElementById('inv_ioPhone').value = '';
      document.getElementById('inv_leads').value = '';

      activeSections = [];
      renderSuggestedCards();

      switchStage(1);
      updateQADisplay();
      triggerAllFieldValidations();
      alert('All previous entries cleared. Ready for New FIR intake.');
    }

    // =========================================================================
    // ACCURATE MICROPHONE RECORDING & TRANSCRIPTION
    // =========================================================================
    async function toggleMic() {
      if (isRecording) {
        await stopRecording();
      } else {
        await startRecording();
      }
    }

    async function startRecording() {
      const engine = document.getElementById('sttEngine').value;
      const lang = document.getElementById('appLang').value;
      recordedPcmChunks = [];
      isRecording = true;

      document.getElementById('btnMicStage1').classList.add('recording');
      document.getElementById('btnMicStage1').innerText = '⏹️';
      document.getElementById('btnBulkMic').innerText = '⏹️ Stop Speaking';
      document.getElementById('bulkMicStatus').innerText = 'Status: Listening...';
      document.getElementById('qaMicStatus').innerText = 'Listening... Speak clearly';

      // 1. Chrome Native Speech Recognition
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (engine === 'chrome' && SpeechRecognition) {
        try {
          nativeRecognizer = new SpeechRecognition();
          nativeRecognizer.continuous = true;
          nativeRecognizer.interimResults = true;
          const langMap = { 'mr': 'mr-IN', 'hi': 'hi-IN', 'en-in': 'en-IN', 'gu': 'gu-IN', 'te': 'te-IN' };
          nativeRecognizer.lang = langMap[lang] || 'mr-IN';

          nativeRecognizer.onresult = (event) => {
            let finalTranscript = '';
            for (let i = event.resultIndex; i < event.results.length; ++i) {
              if (event.results[i].isFinal) finalTranscript += event.results[i][0].transcript;
            }
            if (finalTranscript) {
              const activeTextarea = (document.getElementById('qaWizardView').style.display !== 'none')
                ? document.getElementById('qaCurrentAnswer')
                : document.getElementById('bulkNarrationText');
              activeTextarea.value = (activeTextarea.value ? activeTextarea.value + ' ' : '') + finalTranscript.trim();
              normalizeCurrentField();
            }
          };

          nativeRecognizer.onerror = (e) => console.warn('Chrome speech error:', e.error);
          nativeRecognizer.start();
          return;
        } catch(e) {
          console.warn('Chrome speech failed, falling back to Faster-Whisper:', e);
        }
      }

      // 2. Faster-Whisper AI / Vosk Audio Capture
      try {
        mediaStream = await navigator.mediaDevices.getUserMedia({
          audio: { channelCount: 1, sampleRate: 16000, echoCancellation: true, noiseSuppression: true, autoGainControl: true }
        });

        audioContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
        const source = audioContext.createMediaStreamSource(mediaStream);

        processorNode = audioContext.createScriptProcessor(4096, 1, 1);
        processorNode.onaudioprocess = (e) => {
          if (!isRecording) return;
          const float32 = e.inputBuffer.getChannelData(0);
          
          let sum = 0;
          for (let i = 0; i < float32.length; i++) sum += float32[i] * float32[i];
          const rms = Math.sqrt(sum / float32.length);
          const level = Math.min(100, Math.round(rms * 400));
          document.getElementById('qaVuLevel').style.width = level + '%';
          document.getElementById('qaMicStatus').innerText = `Listening (${level}%)`;

          // Collect Float32 samples for Faster-Whisper
          recordedPcmChunks.push(new Float32Array(float32));
        };

        source.connect(processorNode);
        processorNode.connect(audioContext.destination);
      } catch (err) {
        console.error('Mic access error:', err);
        alert('Microphone permission denied or not available.');
        stopRecording();
      }
    }

    async function stopRecording() {
      if (!isRecording && !nativeRecognizer && recordedPcmChunks.length === 0) return;
      isRecording = false;

      if (nativeRecognizer) {
        try { nativeRecognizer.stop(); } catch(e){}
        nativeRecognizer = null;
      }

      document.getElementById('btnMicStage1').classList.remove('recording');
      document.getElementById('btnMicStage1').innerText = '🎙️';
      document.getElementById('btnBulkMic').innerText = '🎙️ Start Speaking';
      document.getElementById('bulkMicStatus').innerText = 'Status: Idle';
      document.getElementById('qaMicStatus').innerText = 'Transcribing with Faster-Whisper...';
      document.getElementById('qaVuLevel').style.width = '0%';

      if (processorNode) {
        processorNode.disconnect();
        processorNode = null;
      }
      if (audioContext) {
        audioContext.close();
        audioContext = null;
      }
      if (mediaStream) {
        mediaStream.getTracks().forEach(track => track.stop());
        mediaStream = null;
      }

      // If we collected audio chunks, send WAV to Faster-Whisper on server
      if (recordedPcmChunks.length > 0) {
        const totalSamples = recordedPcmChunks.reduce((acc, cur) => acc + cur.length, 0);
        if (totalSamples > 3000) {
          const merged = new Float32Array(totalSamples);
          let offset = 0;
          for (const chunk of recordedPcmChunks) {
            merged.set(chunk, offset);
            offset += chunk.length;
          }
          recordedPcmChunks = [];

          const wavBlob = encodeWavBlob(merged, 16000);
          const currentTarget = questions[currentQIndex] ? questions[currentQIndex].target_field : '';
          const lang = document.getElementById('appLang').value;

          try {
            const res = await fetch(`/api/transcribe_audio?lang=${lang}&field=${currentTarget}`, {
              method: 'POST',
              headers: { 'Content-Type': 'audio/wav' },
              body: wavBlob
            });
            const data = await res.json();
            if (data.text) {
              const activeTextarea = (document.getElementById('qaWizardView').style.display !== 'none')
                ? document.getElementById('qaCurrentAnswer')
                : document.getElementById('bulkNarrationText');

              activeTextarea.value = (activeTextarea.value ? activeTextarea.value + ' ' : '') + data.text;
            }
          } catch (e) {
            console.error('Whisper transcribe error:', e);
          }
        }
      }

      document.getElementById('qaMicStatus').innerText = 'Mic: Ready (Click to speak)';
      normalizeCurrentField();
    }

    function encodeWavBlob(samples, sampleRate = 16000) {
      const buffer = new ArrayBuffer(44 + samples.length * 2);
      const view = new DataView(buffer);
      function writeStr(offset, str) {
        for (let i = 0; i < str.length; i++) view.setUint8(offset + i, str.charCodeAt(i));
      }
      writeStr(0, 'RIFF');
      view.setUint32(4, 36 + samples.length * 2, true);
      writeStr(8, 'WAVE');
      writeStr(12, 'fmt ');
      view.setUint32(16, 16, true);
      view.setUint16(20, 1, true); // PCM
      view.setUint16(22, 1, true); // Mono
      view.setUint32(24, sampleRate, true);
      view.setUint32(28, sampleRate * 2, true);
      view.setUint16(32, 2, true);
      view.setUint16(34, 16, true); // 16-bit
      writeStr(36, 'data');
      view.setUint32(40, samples.length * 2, true);

      let offset = 44;
      for (let i = 0; i < samples.length; i++, offset += 2) {
        let s = Math.max(-1, Math.min(1, samples[i]));
        view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
      }
      return new Blob([view], { type: 'audio/wav' });
    }

    // =========================================================================
    // SECTION SUGGESTIONS & LAW SEARCH
    // =========================================================================
    async function analyzeTextForSections(text) {
      try {
        const res = await fetch('/api/suggest_sections', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: text, gender: document.getElementById('f_gender').value })
        });
        const suggestions = await res.json();
        activeSections = suggestions;
        renderSuggestedCards();
        updateFormActSectionsField();
      } catch (e) {
        console.error('Error suggesting sections:', e);
      }
    }

    function renderSuggestedCards() {
      const container = document.getElementById('suggestedCardsContainer');
      container.innerHTML = '';

      if (!activeSections.length) {
        container.innerHTML = '<div style="color:#64748B; padding:14px;">No sections added yet. Narrate incident facts in Stage 1 or search below.</div>';
        return;
      }

      activeSections.forEach((sec, idx) => {
        const isCog = sec.cognizable === 'Cognizable';
        const isBail = sec.bailable === 'Bailable';
        const card = document.createElement('div');
        card.className = `sec-card ${isCog ? 'cognizable' : ''}`;
        card.innerHTML = `
          <div>
            <div class="sec-header">
              <span class="sec-code">${sec.act} ${sec.section}</span>
              <div class="sec-badges">
                <span class="badge ${isCog ? 'badge-cog' : 'badge-noncog'}">${sec.cognizable}</span>
                <span class="badge ${isBail ? 'badge-bail' : 'badge-nonbail'}">${sec.bailable}</span>
              </div>
            </div>
            <div class="sec-title">${sec.title}</div>
            <div class="sec-title-mr">${sec.title_mr || ''}</div>
            <div class="sec-punishment">⚖️ Punishment: ${sec.punishment || 'Prescribed by statute'}</div>
            <div class="sec-trigger">🎯 Triggers: ${(sec.trigger_keywords || []).join(', ') || 'Case facts'}</div>
          </div>
          <div class="sec-actions">
            <button class="btn btn-outline" style="color:#DC2626; padding:4px 10px; font-size:12px;" onclick="removeSection(${idx})">✕ Remove Section</button>
          </div>
        `;
        container.appendChild(card);
      });
    }

    function removeSection(index) {
      activeSections.splice(index, 1);
      renderSuggestedCards();
      updateFormActSectionsField();
    }

    function updateFormActSectionsField() {
      const list = activeSections.map(s => `${s.act} ${s.section}`);
      document.getElementById('f_actAndSections').value = list.join(', ');
    }

    async function searchLaws(query) {
      if (!query.trim()) {
        document.getElementById('searchResultsList').innerHTML = '';
        return;
      }
      try {
        const res = await fetch(`/api/search_laws?q=${encodeURIComponent(query)}&limit=6`);
        const results = await res.json();
        const listEl = document.getElementById('searchResultsList');
        listEl.innerHTML = '';

        if (!results.length) {
          listEl.innerHTML = '<span style="font-size:13px; color:#64748B;">No laws matching query in BNS 2023 / Police Act / MV Act.</span>';
          return;
        }

        results.forEach(item => {
          const row = document.createElement('div');
          row.style = 'background:#F8FAFC; padding:10px 14px; border-radius:6px; border:1px solid #E2E8F0; display:flex; justify-content:space-between; align-items:center;';
          row.innerHTML = `
            <div>
              <strong style="color:var(--navy);">${item.act} Section ${item.section}:</strong>
              <span style="font-weight:600; margin-left:6px;">${item.title} (${item.title_mr || ''})</span>
              <div style="font-size:11px; color:#64748B; margin-top:2px;">${item.punishment} | ${item.cognizable}, ${item.bailable}</div>
            </div>
            <button class="btn btn-primary" style="padding:4px 10px; font-size:12px;" onclick='addManualSection(${JSON.stringify(item)})'>+ Add to FIR</button>
          `;
          listEl.appendChild(row);
        });
      } catch (e) {
        console.error('Error searching laws:', e);
      }
    }

    function addManualSection(secItem) {
      if (!activeSections.some(s => s.act === secItem.act && s.section === secItem.section)) {
        activeSections.push({
          act: secItem.act,
          section: secItem.section,
          title: secItem.title,
          title_mr: secItem.title_mr,
          cognizable: secItem.cognizable,
          bailable: secItem.bailable,
          punishment: secItem.punishment,
          trigger_keywords: ["Manually added by Officer"]
        });
        renderSuggestedCards();
        updateFormActSectionsField();
        alert(`Added ${secItem.act} Section ${secItem.section} to FIR.`);
      }
    }

    async function refreshSuggestions() {
      const text = document.getElementById('f_firContents').value;
      if (!text) {
        alert('Please enter or record statement in Item 12 first.');
        return;
      }
      await analyzeTextForSections(text);
      alert('Statutory suggestions re-analyzed.');
    }

    async function processBulkAndAdvance() {
      stopRecording();
      const text = document.getElementById('bulkNarrationText').value.trim();
      if (!text) {
        alert('Please enter or speak narration text.');
        return;
      }
      const lang = document.getElementById('appLang').value;
      try {
        const res = await fetch('/api/extract', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: text, lang: lang })
        });
        const extracted = await res.json();
        
        // Auto-fill FORM-IF1 fields
        for (const [key, val] of Object.entries(extracted)) {
          const el = document.getElementById('f_' + key);
          if (el && val) {
            el.value = val;
          }
        }
        if (extracted.suggestedSections) {
          activeSections = extracted.suggestedSections;
        }
        triggerAllFieldValidations();
        switchStage(2);
      } catch (e) {
        console.error('Error extracting fields:', e);
      }
    }

    function exportJSON() {
      const docket = {
        meta: {
          system: "Voice-to-FIR Section 173 BNSS",
          generated_at: new Date().toISOString(),
          format: "FORM-IF1 Integrated Police Record"
        },
        form_if1: {
          district: document.getElementById('f_district').value,
          police_station: document.getElementById('f_policeStation').value,
          year: document.getElementById('f_year').value,
          fir_no: document.getElementById('f_firNo').value,
          fir_date_time: document.getElementById('f_firDateTime').value,
          acts_sections: document.getElementById('f_actAndSections').value,
          date_occurrence: document.getElementById('f_dateOfOccurrence').value,
          time_occurrence: document.getElementById('f_timeOfOccurrence').value,
          place_occurrence: document.getElementById('f_placeOfOccurrence').value,
          complainant: {
            name: document.getElementById('f_complainantName').value,
            gender: document.getElementById('f_gender').value,
            relative_name: document.getElementById('f_fatherOrHusbandName').value,
            age: document.getElementById('f_dobOrAge').value,
            address: document.getElementById('f_address').value,
            phone: document.getElementById('f_phone').value,
            uid: document.getElementById('f_uidNo').value
          },
          accused: {
            name: document.getElementById('f_accusedName').value,
            details: document.getElementById('f_accusedDetails').value
          },
          stolen_properties: document.getElementById('f_stolenProperties').value,
          total_value: document.getElementById('f_totalValue').value,
          statement: document.getElementById('f_firContents').value
        },
        sections_applied: activeSections,
        investigation: {
          io_name: document.getElementById('inv_ioName').value,
          io_rank: document.getElementById('inv_ioRank').value,
          io_belt: document.getElementById('inv_ioBelt').value,
          io_phone: document.getElementById('inv_ioPhone').value,
          initial_leads: document.getElementById('inv_leads').value,
          checklist: {
            crime_scene_inspection: document.getElementById('chk1').checked,
            spot_panchanama: document.getElementById('chk2').checked,
            cctv_seizure: document.getElementById('chk3').checked,
            cdr_dump: document.getElementById('chk4').checked,
            witness_statement_180_bnss: document.getElementById('chk5').checked,
            seizure_memo: document.getElementById('chk6').checked,
            medical_mlc: document.getElementById('chk7').checked
          }
        }
      };

      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(docket, null, 2));
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute("href", dataStr);
      downloadAnchor.setAttribute("download", `FIR_${(document.getElementById('f_firNo').value || 'DOCKET').replace('/', '_')}.json`);
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
    }

    function buildPMSCaseRecord() {
      const activeSections = [];
      document.querySelectorAll('#selectedSectionsList .badge-bns').forEach(b => {
        activeSections.push(b.innerText.replace('✕', '').trim());
      });

      const psName = document.getElementById('f_policeStation').value || document.getElementById('f_district').value || 'Maharashtra Police';
      const firNo = document.getElementById('f_firNo').value || '0142';
      const year = document.getElementById('f_year').value || '2026';
      const fullCaseNo = firNo.includes('/') ? firNo : (firNo + '/' + year);
      const secSummary = activeSections.length ? activeSections.slice(0, 3).join(', ') : (document.getElementById('f_actAndSections').value || 'Section 173 BNSS');

      const compName = document.getElementById('f_complainantName').value || 'Complainant';
      const phone = document.getElementById('f_phone').value;
      const fullComplainant = phone ? (compName + ' (' + phone + ')') : compName;

      return {
        id: 'pms-voice-' + Date.now(),
        module_key: 'bnss',
        moduleKey: 'bnss',
        title: 'FIR ' + fullCaseNo + ': ' + secSummary,
        case_number: fullCaseNo,
        description: document.getElementById('f_firContents').value || 'Voice-recorded First Information Report under Section 173 BNSS.',
        complainant: fullComplainant,
        accused: document.getElementById('f_accusedName').value || 'Unknown Accused (अज्ञात इसम)',
        location: document.getElementById('f_placeOfOccurrence').value || '',
        incident_date: new Date().toISOString(),
        priority: activeSections.some(s => s.includes('304') || s.includes('103') || s.includes('64') || s.includes('111')) ? 'Critical' : 'High',
        status: 'Pending',
        assigned_officer: ((document.getElementById('inv_ioRank').value || '') + ' ' + (document.getElementById('inv_ioName').value || '')).trim() || 'Investigating Officer',
        assigned_officer_uid: null,
        sub_category: 'FORM-IF1 Section 173 BNSS',
        created_by: 'Voice-to-FIR AI Workstation',
        station_name: psName,
        extra_fields: {
          source: 'Voice-to-FIR AI Workstation',
          statutory_act: 'Bharatiya Nagarik Suraksha Sanhita (BNSS) 2023',
          form_type: 'FORM-IF1 (Integrated Form 1)',
          selected_sections: activeSections,
          synced_at: new Date().toISOString(),
          fir_fields: {
            district: document.getElementById('f_district').value,
            policeStation: document.getElementById('f_policeStation').value,
            year: document.getElementById('f_year').value,
            firNo: document.getElementById('f_firNo').value,
            firDateTime: document.getElementById('f_firDateTime').value,
            actsAndSections: document.getElementById('f_actAndSections').value,
            dateOfOccurrence: document.getElementById('f_dateOfOccurrence').value,
            timeOfOccurrence: document.getElementById('f_timeOfOccurrence').value,
            placeOfOccurrence: document.getElementById('f_placeOfOccurrence').value,
            complainantName: document.getElementById('f_complainantName').value,
            gender: document.getElementById('f_gender').value,
            fatherOrHusbandName: document.getElementById('f_fatherOrHusbandName').value,
            dobOrAge: document.getElementById('f_dobOrAge').value,
            address: document.getElementById('f_address').value,
            phone: document.getElementById('f_phone').value,
            uidNo: document.getElementById('f_uidNo').value,
            accusedName: document.getElementById('f_accusedName').value,
            accusedDetails: document.getElementById('f_accusedDetails').value,
            stolenProperties: document.getElementById('f_stolenProperties').value,
            totalValue: document.getElementById('f_totalValue').value,
            firContents: document.getElementById('f_firContents').value,
            ioName: document.getElementById('inv_ioName').value,
            ioRank: document.getElementById('inv_ioRank').value,
            ioBelt: document.getElementById('inv_ioBelt').value,
            ioPhone: document.getElementById('inv_ioPhone').value
          }
        }
      };
    }

    async function syncWithPMSPortal() {
      const pmsRecord = buildPMSCaseRecord();

      // 1. Post to local sync endpoint
      try {
        await fetch('/api/sync_case', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(pmsRecord)
        });
      } catch(e) {
        console.warn('Local API sync warn:', e);
      }

      // 2. Broadcast via BroadcastChannel
      try {
        const bc = new BroadcastChannel('pms_case_sync');
        bc.postMessage({ type: 'PMS_VOICE_FIR_SYNC', data: pmsRecord });
      } catch(e) {}

      // 3. Save to localStorage
      try {
        localStorage.setItem('pms_latest_voice_fir', JSON.stringify(pmsRecord));
        localStorage.setItem('pms_voice_sync_timestamp', Date.now().toString());
      } catch(e) {}

      // 4. Send to window.opener if opened from PMS portal tab
      try {
        if (window.opener && !window.opener.closed) {
          window.opener.postMessage({ type: 'PMS_VOICE_FIR_SYNC', data: pmsRecord }, '*');
        }
      } catch(e) {}

      // 4b. Send to window.parent if embedded in iframe inside PMS App
      try {
        if (window.parent && window.parent !== window) {
          window.parent.postMessage({ type: 'PMS_VOICE_FIR_SYNC', data: pmsRecord }, '*');
        }
      } catch(e) {}

      // 5. Show confirmation modal
      const detailsDiv = document.getElementById('pmsSyncDetails');
      if (detailsDiv) {
        detailsDiv.innerHTML = `
          <div><strong>Case Number:</strong> ${pmsRecord.case_number}</div>
          <div><strong>Title:</strong> ${pmsRecord.title}</div>
          <div><strong>Station:</strong> ${pmsRecord.station_name}</div>
          <div><strong>Complainant:</strong> ${pmsRecord.complainant}</div>
          <div><strong>Accused:</strong> ${pmsRecord.accused}</div>
          <div><strong>Status:</strong> <span style="color:#00C853; font-weight:700;">Synced Live</span></div>
        `;
      }
      const modal = document.getElementById('pmsSyncModal');
      if (modal) {
        modal.style.display = 'flex';
      }
    }

    function returnToPMSPortal() {
      closePMSSyncModal();
      if (window.opener && !window.opener.closed) {
        window.opener.focus();
      } else {
        window.focus();
      }
    }

    function closePMSSyncModal() {
      const modal = document.getElementById('pmsSyncModal');
      if (modal) modal.style.display = 'none';
    }
  </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    static_file = os.path.join(BASE_DIR, "voice_to_fir_feature", "static", "index.html")
    if os.path.exists(static_file):
        try:
            with open(static_file, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read())
        except Exception:
            pass
    return HTML_PAGE

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8005)
    parser.add_argument("--host", type=str, default="0.0.0.0")
    args, _ = parser.parse_known_args()
    print(f"[+] Starting Voice-to-FIR 4-Stage Pipeline on http://localhost:{args.port} ...")
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
