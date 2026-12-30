/// Configuration constants for Voice-to-FIR app.
/// Defines supported languages, offline ASR engine types, download URLs, and storage paths.
library;

enum AsrEngineType {
  vosk,
  whisperGgml,
}

class LanguageConfig {
  final String code;
  final String displayName;
  final String nativeName;
  final AsrEngineType engineType;
  final String engineDisplayName;
  final String modelName;
  final String downloadUrl;
  final String localFolderName;
  final int estimatedSizeBytes;

  const LanguageConfig({
    required this.code,
    required this.displayName,
    required this.nativeName,
    required this.engineType,
    required this.engineDisplayName,
    required this.modelName,
    required this.downloadUrl,
    required this.localFolderName,
    required this.estimatedSizeBytes,
  });
}

class AppConfig {
  static const String appTitle = 'Voice-to-FIR';
  static const String officialFormTitle =
      'FORM-IF1 (Integrated Form) — First Information Report';
  static const String legalHeader =
      'Under Section 173 Bharatiya Nagarik Suraksha Sanhita (BNSS), 2023';
  static const String legalActReference =
      'Offences cited under Bharatiya Nyaya Sanhita (BNS), 2023';

  /// Supported languages catalog.
  /// Architected so new languages (Marathi, Kannada, Bengali, etc.) can be
  /// added simply by registering a new entry here.
  static const List<LanguageConfig> supportedLanguages = [
    LanguageConfig(
      code: 'hi',
      displayName: 'Hindi',
      nativeName: 'हिन्दी',
      engineType: AsrEngineType.vosk,
      engineDisplayName: 'Vosk ASR',
      modelName: 'vosk-model-small-hi-0.22',
      downloadUrl:
          'https://alphacephei.com/vosk/models/vosk-model-small-hi-0.22.zip',
      localFolderName: 'vosk-model-small-hi-0.22',
      estimatedSizeBytes: 44040192, // ~42 MB
    ),
    LanguageConfig(
      code: 'en-in',
      displayName: 'Indian English',
      nativeName: 'English (India)',
      engineType: AsrEngineType.vosk,
      engineDisplayName: 'Vosk ASR',
      modelName: 'vosk-model-small-en-in-0.4',
      downloadUrl:
          'https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip',
      localFolderName: 'vosk-model-small-en-in-0.4',
      estimatedSizeBytes: 37748736, // ~36 MB
    ),
    LanguageConfig(
      code: 'te',
      displayName: 'Telugu',
      nativeName: 'తెలుగు',
      engineType: AsrEngineType.vosk,
      engineDisplayName: 'Vosk ASR',
      modelName: 'vosk-model-small-te-0.42',
      downloadUrl:
          'https://alphacephei.com/vosk/models/vosk-model-small-te-0.42.zip',
      localFolderName: 'vosk-model-small-te-0.42',
      estimatedSizeBytes: 45088768, // ~43 MB
    ),
    LanguageConfig(
      code: 'gu',
      displayName: 'Gujarati',
      nativeName: 'ગુજરાતી',
      engineType: AsrEngineType.vosk,
      engineDisplayName: 'Vosk ASR',
      modelName: 'vosk-model-small-gu-0.42',
      downloadUrl:
          'https://alphacephei.com/vosk/models/vosk-model-small-gu-0.42.zip',
      localFolderName: 'vosk-model-small-gu-0.42',
      estimatedSizeBytes: 46137344, // ~44 MB
    ),
    LanguageConfig(
      code: 'ta',
      displayName: 'Tamil',
      nativeName: 'தமிழ்',
      engineType: AsrEngineType.whisperGgml,
      engineDisplayName: 'IndicWhisper (whisper.cpp GGML)',
      modelName: 'ggml-ta-small.bin',
      downloadUrl:
          'https://huggingface.co/ukta-app/indic-whisper-ggml/resolve/main/ggml-ta-small.bin',
      localFolderName: 'indicwhisper-tamil-ggml',
      estimatedSizeBytes: 190085487, // ~181 MB
    ),
  ];

  static LanguageConfig getLanguage(String code) {
    return supportedLanguages.firstWhere(
      (lang) => lang.code == code,
      orElse: () => supportedLanguages.first,
    );
  }
}
