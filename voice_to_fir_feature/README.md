# Voice-to-FIR Feature for Police Management System (PMS)
### Official Integrated FORM-IF1 (Section 173 BNSS) AI Workstation

A modular, self-contained AI workstation for police stations that converts spoken Marathi, Hindi, and English complaints into official First Information Reports (**FORM-IF1 Section 173 BNSS**) and integrates with **PMS (Police Management System / Khakhi Diary)** without altering any existing PMS backend code.

---

## 🌟 Key Features

1. **One plain page**: choose the language, press the mic next to a box, speak. One Print button. The design is left to the front end.
2. **Offline speech recognition on the CPU**:
   - Hindi, and names and places in every language: the Hindi Vosk model in `../models/vosk-model-small-hi-0.22`. Take that folder
     along when this one is moved; without it Whisper is used, which is much weaker on Indian names.
   - Other Marathi and English answers: Faster-Whisper small.
   - District and police station: matched by sound against the official lists of all India. Sure: filled in.
     Not sure: up to three names to pick from, and the words as heard. Not a place ("chori"): never filled in.
   - The mic turns itself off when a place, a name, the gender, a 10-digit mobile or a 12-digit Aadhaar number is complete.
     For the other boxes press the mic again.
   - Names are written as heard; other spellings are only offered.
3. **Spoken dates, times and numbers** in Hindi, Marathi and English are written as figures.
4. **165+ Legal Terms Glossary**:
   - Searchable legal dictionary modal with BNSS/BNS/BSA statutory references, Marathi/Hindi translations, and practical police FIR tips.
5. **Zero Backend Edit PMS Integration**:
   - 1-click **Export PMS CaseRecord JSON** matching pps.cases.models.CaseRecord (module_key="bnss").

---

## 🚀 How to Run Standalone

1. Install requirements:
   `ash
   pip install -r requirements.txt
   `
2. Start the AI service on your desired port:
   `ash
   python standalone_service.py --port 8000
   `
3. Open your browser:
   `
   http://localhost:8000/
   `

---

## Places

- `places.json` is made by `python build_places.py` from the saved official pages in `sources/`: every state, district and
  sub-district, all 1,029 Rajasthan stations, Nagpur City and Nashik Rural. Other states have no stations yet, so their
  station box keeps whatever was heard.
- What people call a station when it is not its name (Burdi for Sitabuldi) goes in `STATION_ALSO` in `build_places.py`.
- `surnames.json` is the list used for spelling suggestions. Add names there.

## API used by the page

`POST /api/transcribe_audio?lang=hi&field=district&district=&last=` with a 16 kHz mono WAV returns
`{value, choices, done, raw}`. Send the sound so far about once a second, and the last `value` as `last`; stop the mic when
`done` is true. `state=RJ` limits places to one state. `GET /api/places` gives every district with its stations.

## 📚 Law data and section suggestions

- `law_data.json` has the PMS acts (54 acts, 3,494 sections). When PMS gets new acts, run
  `python build_law_data.py C:/PMS-App/backend/data/acts` and restart the service.
- `everyday_words.json` links words people say in English, Hindi and Marathi to the words of the Acts.
  When a complaint finds no section, add the word there. English words also become hints for the speech model.
- Check everything with `python test_voice_to_fir.py`. `cases_eval.json` has the test complaints; add real ones there.
- The Acts data does not say if a section is cognizable or bailable, so those cards say "Check".

---

## 📁 File Structure

`
voice_to_fir_feature/
├── __init__.py               # Clean public API exports
├── standalone_service.py     # Independent local service runner
├── router.py                 # FastAPI APIRouter with all API endpoints
├── transcriber.py            # Hindi Vosk model and Faster-Whisper Small
├── normalizer.py             # Spoken date/number/currency normalizer
├── legal_db.py               # Complete BNS 2023 statutory catalog & matcher
├── legal_glossary.py         # 165+ legal terms dictionary & search
├── extractor_py.py           # FORM-IF1 field extraction engine
├── pms_connector.py          # Formats FIR dockets into PMS CaseRecord schema
├── static/
│   └── index.html            # Plain test page
├── requirements.txt          # Minimal Python dependencies
└── README.md                 # Documentation
`

---

## 🔗 PMS Schema Compatibility

When you click **\"📁 Export PMS CaseRecord JSON\"** in Stage 4, it generates a JSON file pre-formatted for your PMS CaseRecord model:

`json
{
  \"id\": \"pms-1726132456\",
  \"module_key\": \"bnss\",
  \"title\": \"FIR 0142/2026: BNS 304, BNS 303(2)\",
  \"case_number\": \"0142/2026\",
  \"description\": \"Full incident statement recorded from complainant...\",
  \"complainant\": \"अमोल तायडे (9822012345)\",
  \"accused\": \"2 unknown persons on black Pulsar motorcycle\",
  \"location\": \"Sitabuldi, Liberty Chowk\",
  \"incident_date\": \"2026-09-12T21:00:00\",
  \"priority\": \"Critical\",
  \"status\": \"Pending\",
  \"assigned_officer\": \"PSI Amol Patil\",
  \"station_name\": \"Sitabuldi Police Station\",
  \"extra_fields\": {
    \"form_type\": \"FORM-IF1 (Integrated Form 1)\",
    \"selected_sections\": [\"BNS 304\", \"BNS 303(2)\"],
    \"fir_fields\": { ... },
    \"investigation_docket\": { ... }
  }
}
`

Zero modifications to your existing PMS database, models, or settings are required!
