import 'package:flutter/foundation.dart';
import '../config.dart';
import 'model_manager.dart';
import 'speech_recognizer.dart';
import 'vosk_engine.dart';
import 'whisper_engine.dart';

/// Factory and manager for dynamically switching offline speech recognizers.
/// Designed for easy pluggability so new languages (Marathi, Bengali, Kannada, etc.)
/// can be added without modifying the core UI or workflow.
class RecognizerFactory {
  static final RecognizerFactory _instance = RecognizerFactory._internal();
  factory RecognizerFactory() => _instance;
  RecognizerFactory._internal();

  final Map<String, SpeechRecognizer> _cachedRecognizers = {};
  final ModelManager _modelManager = ModelManager();
  String _currentLanguageCode = 'en-in';

  String get currentLanguageCode => _currentLanguageCode;
  LanguageConfig get currentConfig => AppConfig.getLanguage(_currentLanguageCode);

  /// Returns or creates the appropriate SpeechRecognizer for the specified language.
  SpeechRecognizer getRecognizer(String languageCode) {
    _currentLanguageCode = languageCode;
    if (_cachedRecognizers.containsKey(languageCode)) {
      return _cachedRecognizers[languageCode]!;
    }

    final config = AppConfig.getLanguage(languageCode);
    final SpeechRecognizer engine;

    switch (config.engineType) {
      case AsrEngineType.vosk:
        engine = VoskRecognizerEngine(config);
        break;
      case AsrEngineType.whisperGgml:
        engine = WhisperRecognizerEngine(config);
        break;
    }

    _cachedRecognizers[languageCode] = engine;
    return engine;
  }

  /// Checks if the model files for the current language exist on device.
  Future<bool> isCurrentModelAvailable() async {
    return isModelAvailable(_currentLanguageCode);
  }

  /// Checks if the model files for any language code exist on device.
  Future<bool> isModelAvailable(String languageCode) async {
    final config = AppConfig.getLanguage(languageCode);
    return _modelManager.isModelAvailable(config);
  }

  /// Switches language, initializes the engine in background, and reports readiness.
  Future<SpeechRecognizer> switchLanguage(String languageCode) async {
    _currentLanguageCode = languageCode;
    final engine = getRecognizer(languageCode);

    try {
      final available = await engine.isModelAvailable();
      if (available) {
        await engine.loadModel();
      } else {
        debugPrint('[RecognizerFactory] Model not downloaded for $languageCode. Demo mode ready.');
      }
    } catch (e) {
      debugPrint('[RecognizerFactory] Error initializing engine for $languageCode: $e');
    }

    return engine;
  }

  /// Cleans up all cached engines and native resources.
  void dispose() {
    for (final engine in _cachedRecognizers.values) {
      engine.dispose();
    }
    _cachedRecognizers.clear();
  }
}
