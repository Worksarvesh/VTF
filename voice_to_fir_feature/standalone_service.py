"""
Standalone Microservice Runner for Voice-to-FIR System.
Runs completely isolated from PMS backend.
Usage:
    python standalone_service.py --port 8000
    python standalone_service.py --port 8005
"""

import sys
import os
import argparse
import threading
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure package directory is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from router import voice_to_fir_router
from transcriber import get_whisper_model

def create_app() -> FastAPI:
    app = FastAPI(
        title="Voice-to-FIR AI Workstation",
        description="Standalone Voice-to-FIR System for Indian Police (FORM-IF1 Section 173 BNSS)",
        version="2.0.0"
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(voice_to_fir_router)
    return app

app = create_app()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Voice-to-FIR Standalone Service")
    parser.add_argument("--port", type=int, default=8000, help="Port to run on (default 8000)")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to bind to (default 0.0.0.0)")
    args = parser.parse_args()

    print("=" * 70)
    print("   VOICE-TO-FIR AI WORKSTATION (FORM-IF1 Section 173 BNSS)")
    print("   Pre-aligned with Police Management System (PMS)")
    print("=" * 70)
    print(f"[+] Server URL: http://localhost:{args.port}/")
    print(f"[+] API Documentation: http://localhost:{args.port}/docs")
    print(f"[+] Export format: CCTNS FORM-IF1 & PMS CaseRecord")
    print("=" * 70)

    threading.Thread(target=get_whisper_model, daemon=True).start()  # so the first answer is not slow
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")
