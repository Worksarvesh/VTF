# Offline ASR Models Directory

This directory stores the on-device offline speech recognition weights for the Voice-to-FIR system.

> **Important**: Model weight archives are excluded from git version control due to their binary size (~35 MB to ~75 MB each). You can either let the app download them on-demand via the **"Download Offline Model"** button, run `python scripts/download_models.py`, or manually extract them as documented below.

---

## Supported Offline Language Models

| Language | Engine | Model Package | Download Link | Local Extraction Directory | Size |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Hindi** (`hi`) | Vosk ASR | `vosk-model-small-hi-0.22` | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-hi-0.22.zip) | `models/vosk-model-small-hi-0.22/` | ~42 MB |
| **Indian English** (`en-in`) | Vosk ASR | `vosk-model-small-en-in-0.4` | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip) | `models/vosk-model-small-en-in-0.4/` | ~36 MB |
| **Telugu** (`te`) | Vosk ASR | `vosk-model-small-te-0.42` | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-te-0.42.zip) | `models/vosk-model-small-te-0.42/` | ~43 MB |
| **Gujarati** (`gu`) | Vosk ASR | `vosk-model-small-gu-0.42` | [Download ZIP](https://alphacephei.com/vosk/models/vosk-model-small-gu-0.42.zip) | `models/vosk-model-small-gu-0.42/` | ~44 MB |
| **Tamil** (`ta`) | IndicWhisper (whisper.cpp GGML) | `indicwhisper-tamil-tiny-q5_1.bin` | [Download GGML Model](https://huggingface.co/ai4bharat/indicwhisper-tamil-ggml/resolve/main/ggml-model-q5_1.bin) | `models/indicwhisper-tamil-ggml/` | ~75 MB |

---

## Storage Directory on Target Devices

### Android (Physical Devices / Emulators)
Models are stored in the application documents directory:
```
/data/data/in.gov.police.voice_to_fir/app_flutter/voice_to_fir_models/
├── vosk-model-small-hi-0.22/
│   ├── am/
│   ├── conf/
│   └── graph/
├── vosk-model-small-en-in-0.4/
├── vosk-model-small-te-0.42/
├── vosk-model-small-gu-0.42/
└── indicwhisper-tamil-ggml/
    └── indicwhisper-tamil-tiny-q5_1.bin
```

---

## Safe Demo Mode (Zero Downloads Required)
If you are giving a live presentation or running on a fresh device without downloaded weights, the app automatically enables **Safe Demo Mode**:
- Tap **"Run Demo Simulation"** on any language.
- Realistic complaint narratives type out in real time with simulated audio streaming.
- Form fields auto-populate under Section 173 BNSS with BNS 2023 offences without requiring pre-downloaded weights!
