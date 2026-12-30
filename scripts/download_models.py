#!/usr/bin/env python3
"""
Helper script to download and extract offline ASR models for Voice-to-FIR:
- Hindi: vosk-model-small-hi-0.22
- Indian English: vosk-model-small-en-in-0.4
- Telugu: vosk-model-small-te-0.42
- Gujarati: vosk-model-small-gu-0.42
- Tamil: indicwhisper-tamil-tiny-q5_1 (whisper.cpp GGML)
"""

import argparse
import os
import sys
import urllib.request
import zipfile

MODELS = {
    'hi': {
        'name': 'vosk-model-small-hi-0.22',
        'url': 'https://alphacephei.com/vosk/models/vosk-model-small-hi-0.22.zip',
        'is_zip': True,
        'size_mb': 42,
    },
    'en-in': {
        'name': 'vosk-model-small-en-in-0.4',
        'url': 'https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip',
        'is_zip': True,
        'size_mb': 36,
    },
    'te': {
        'name': 'vosk-model-small-te-0.42',
        'url': 'https://alphacephei.com/vosk/models/vosk-model-small-te-0.42.zip',
        'is_zip': True,
        'size_mb': 43,
    },
    'gu': {
        'name': 'vosk-model-small-gu-0.42',
        'url': 'https://alphacephei.com/vosk/models/vosk-model-small-gu-0.42.zip',
        'is_zip': True,
        'size_mb': 44,
    },
    'ta': {
        'name': 'indicwhisper-tamil-ggml/ggml-ta-small.bin',  # folder must match localFolderName in lib/config.dart
        'url': 'https://huggingface.co/ukta-app/indic-whisper-ggml/resolve/main/ggml-ta-small.bin',
        'is_zip': False,
        'size_mb': 181,
    },
    'mr': {
        'name': 'ggml-mr-base.bin',
        'url': 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin',
        'is_zip': False,
        'size_mb': 148,
    },
}


def reporthook(count, block_size, total_size):
    if total_size > 0:
        percent = int(count * block_size * 100 / total_size)
        mb = (count * block_size) / (1024 * 1024)
        total_mb = total_size / (1024 * 1024)
        sys.stdout.write(f"\rDownloading: {mb:.1f}MB / {total_mb:.1f}MB ({percent}%)")
        sys.stdout.flush()


def download_model(lang_code, output_dir):
    if lang_code not in MODELS:
        print(f"Unknown language: {lang_code}. Supported: {list(MODELS.keys())}")
        return

    meta = MODELS[lang_code]
    temp_path = os.path.join(output_dir, f"temp_{meta['name']}.zip" if meta['is_zip'] else meta['name'])
    os.makedirs(os.path.dirname(temp_path), exist_ok=True)

    print(f"\n[+] Fetching {meta['name']} (~{meta['size_mb']} MB)...")
    try:
        req = urllib.request.Request(meta['url'], headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req) as response, open(temp_path, 'wb') as out_file:
            total_size = int(response.info().get('Content-Length', -1))
            block_size = 65536
            count = 0
            while True:
                chunk = response.read(block_size)
                if not chunk:
                    break
                out_file.write(chunk)
                count += 1
                reporthook(count, block_size, total_size)
        print("\nDownload complete.")

        if meta['is_zip']:
            print(f"Extracting to {output_dir}...")
            with zipfile.ZipFile(temp_path, 'r') as zip_ref:
                zip_ref.extractall(output_dir)
            os.remove(temp_path)
            print(f"Extraction complete and temp archive removed: {output_dir}")
        else:
            print(f"Model file saved to: {temp_path}")

    except Exception as e:
        print(f"\n[!] Error downloading {lang_code}: {e}")


def main():
    parser = argparse.ArgumentParser(description="Download offline ASR models for Voice-to-FIR")
    parser.add_argument(
        '--lang',
        choices=list(MODELS.keys()) + ['all'],
        default='en-in',
        help="Language model to download (default: en-in, or 'all')",
    )
    parser.add_argument(
        '--dest',
        default=os.path.join(os.path.dirname(__file__), '..', 'models'),
        help="Target folder (default: ../models)",
    )
    args = parser.parse_args()

    dest_dir = os.path.abspath(args.dest)
    print(f"Target Directory: {dest_dir}")

    if args.lang == 'all':
        for lang in MODELS:
            download_model(lang, dest_dir)
    else:
        download_model(args.lang, dest_dir)

    print("\nAll requested models processed.")


if __name__ == '__main__':
    main()
