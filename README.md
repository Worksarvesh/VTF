# Voice-to-FIR — Multi-Language Offline Speech-to-Text Demo (Section 173 BNSS)

A standalone, fully offline proof-of-concept mobile and desktop Flutter application built for Indian Police Stations. A police officer or complainant speaks their oral statement in any of 5 supported Indian languages; the system transcribes it on-device, extracts First Information Report (FIR) fields using multilingual rule/regex matching, and auto-populates the official **FORM-IF1 (Integrated Form)** under **Section 173 Bharatiya Nagarik Suraksha Sanhita (BNSS), 2023** with offences cited exclusively under the **Bharatiya Nyaya Sanhita (BNS), 2023** — NOT the repealed Indian Penal Code (IPC).

---

## Supported Languages & Engines

| Language | Engine | Offline Model | Model Size | Model Archive Link |
| :--- | :--- | :--- | :--- | :--- |
| **Hindi** (`hi`) | **Vosk ASR** | `vosk-model-small-hi-0.22` | ~42 MB | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-hi-0.22.zip) |
| **Indian English** (`en-in`) | **Vosk ASR** | `vosk-model-small-en-in-0.4` | ~36 MB | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip) |
| **Telugu** (`te`) | **Vosk ASR** | `vosk-model-small-te-0.42` | ~43 MB | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-te-0.42.zip) |
| **Gujarati** (`gu`) | **Vosk ASR** | `vosk-model-small-gu-0.42` | ~44 MB | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-gu-0.42.zip) |
| **Tamil** (`ta`) | **IndicWhisper (whisper.cpp GGML)** | `indicwhisper-tamil-tiny-q5_1.bin` | ~75 MB | [Download GGML Model](https://huggingface.co/ai4bharat/indicwhisper-tamil-ggml/resolve/main/ggml-model-q5_1.bin) |

---

## Key Features

1. **Section 173 BNSS & BNS 2023 Statutory Compliance**:
   - Implements FORM-IF1 (Integrated Form IF-1) layout.
   - All penal sections are mapped strictly to **Bharatiya Nyaya Sanhita (BNS 2023)**:
     - Theft: **BNS Section 303(2)** (formerly IPC 379)
     - Snatching: **BNS Section 304** (new BNS specific offence)
     - Robbery / Dacoity: **BNS Section 309 / 310** (formerly IPC 392/395)
     - Murder: **BNS Section 103(1)** (formerly IPC 302)
     - Cheating / Fraud: **BNS Section 318** (formerly IPC 420)
     - Hurt / Grievous Hurt: **BNS Section 115(2) / 117** (formerly IPC 323/325)
     - Criminal Intimidation: **BNS Section 351** (formerly IPC 506)
     - Rape / Assault on Woman: **BNS Section 64 / 74** (formerly IPC 376/354)
     - Kidnapping: **BNS Section 137** (formerly IPC 363)
     - House-trespass / Burglary: **BNS Section 331** (formerly IPC 457)
     - Rash & Negligent Driving: **BNS Section 281** (formerly IPC 279)
     - Cruelty / Dowry Death: **BNS Section 85 / 80** (formerly IPC 498A/304B)
     - Cyber Offence: **BNS Section 318(4) r/w Sec 66D IT Act**

2. **Multilingual Rule-Based Field Extractor (`lib/extractor/rule_extractor.dart`)**:
   - Operates **100% offline** (zero external LLM/cloud calls).
   - Normalizes Indic numerals (`०-९`, `౦-౯`, `૦-૯`, `௦-௯`) to ASCII digits `0-9`.
   - Automatically extracts FORM-IF1 fields:
     - **6(a)** Complainant Name
     - **6(b)** Gender
     - **6(c)** Father's / Husband's Name
     - **6(i)** Occupation
     - **6(j)** Address
     - **6(l)** Phone No. (10-digit validation)
     - **3(a)** Date & Time of Occurrence
     - **5(b)** Place of Occurrence
     - **2(i)** Act & Sections (BNS 2023)
     - **Nature of Offence** (derived badge)
     - **12.** First Information Contents (Spoken statement)

3. **Safe Demo Mode**:
   - Each language includes a realistic canned complaint transcript (`lib/extractor/demo_data.dart`).
   - Tapping **"Run Demo Simulation"** streams words in real-time with a live waveform animation and auto-populates FORM-IF1 fields dynamically.
   - Allows foolproof live demonstrations even with zero downloaded model weights or in noisy environments.

4. **Extensible Engine Architecture**:
   - `SpeechRecognizer` abstract interface (`lib/asr/speech_recognizer.dart`).
   - Per-engine implementations: `VoskRecognizerEngine` and `WhisperRecognizerEngine`.
   - `RecognizerFactory`: dynamic runtime switcher. Adding languages (e.g. Marathi, Kannada, Bengali) only requires adding a configuration entry in `lib/config.dart`.

5. **Official PDF FIR Generation & Export**:
   - Formatted for standard Government of India A4 police records.
   - Built-in print preview, printer dispatch, and PDF export via `pdf` and `printing` packages.
   - Export structured JSON to clipboard.

---

## Explicitly Out of Scope for this Demo Phase

The following items are intentionally omitted from this proof-of-concept and reserved for subsequent phases:
- **Device Footprint Optimization**: RAM footprint reduction (<500MB) and low-end device (4GB RAM / 64GB storage) profiling.
- **Backend Sync**: Police Management System (PMS) / CCTNS server synchronization.
- **Excluded FORM-IF1 Sections**:
  - Sr.no / General Diary administrative fields
  - Item 7 (Accused Details Table)
  - Item 9 (Stolen / Recovered Property Table)
  - Item 13 (Action Taken & Investigating Officer / IO assignment)
  - Digital signatures / biometric authentication

---

## Project Structure

```
c:/voice_to_fir/
├── lib/
│   ├── main.dart                       # App entry point & Police theme
│   ├── config.dart                     # Model configs, URLs, language catalog
│   ├── models/
│   │   └── fir_model.dart              # FORM-IF1 data model & JSON serialization
│   ├── asr/
│   │   ├── speech_recognizer.dart      # Abstract ASR engine interface
│   │   ├── vosk_engine.dart            # VoskRecognizerEngine (hi, en-in, te, gu)
│   │   ├── whisper_engine.dart         # WhisperRecognizerEngine (ta via GGML)
│   │   ├── model_manager.dart          # Local storage, Dio download & archive extraction
│   │   └── recognizer_factory.dart     # Dynamic language & engine switcher
│   ├── extractor/
│   │   ├── bns_sections.dart           # BNS 2023 legal offence catalog & matcher
│   │   ├── rule_extractor.dart         # Multilingual regex & numeral normalizer
│   │   └── demo_data.dart              # Canned complaint transcripts per language
│   ├── services/
│   │   └── pdf_export_service.dart     # Official A4 Police FIR PDF generator
│   ├── screens/
│   │   └── fir_form_screen.dart        # Main screen: header, audio controls, FORM-IF1
│   └── widgets/
│       ├── waveform_visualizer.dart    # Live audio waveform animation widget
│       ├── language_selector.dart      # Top bar: language, engine badge & status
│       ├── fir_field_editor.dart       # Section-numbered FORM-IF1 input fields
│       └── model_download_dialog.dart  # On-device model download modal
├── assets/models/
│   └── README.md                       # Download links and directory structure guide
├── scripts/
│   └── download_models.py              # CLI helper to download & unpack models
├── test/
│   ├── bns_mapping_test.dart           # Verifies BNS 2023 vs IPC citations
│   ├── rule_extractor_test.dart        # 5-language field extraction unit tests
│   ├── recognizer_factory_test.dart    # Engine switching & missing model fallback tests
│   └── fir_form_screen_test.dart       # Widget UI test for FORM-IF1
└── pubspec.yaml                        # Dependencies & asset configuration
```

---

## Quick Setup & Execution

### 1. Prerequisites
- Flutter SDK (>= 3.22 / Dart >= 3.4)
- Python 3.8+ (optional, for CLI model downloader script)

### 2. Run Automated Test Suite
Verify legal mappings, rule extractions across all 5 languages, and UI rendering:
```bash
flutter test
```

### 3. Launch the Application
Run on connected device (Android, Windows, or Chrome):
```bash
flutter run
```

### 4. Downloading Offline Models (Optional)
Offline models are optional because **Safe Demo Mode** functions out of the box. To download models:
- **In-App**: Click the **"Download Offline Model"** button in the top bar.
- **Via Python CLI**:
  ```bash
  python scripts/download_models.py --lang all
  # Or download a specific language:
  python scripts/download_models.py --lang hi
  ```
