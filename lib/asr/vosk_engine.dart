import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/foundation.dart';
import 'package:vosk_flutter/vosk_flutter.dart';
import '../config.dart';
import 'model_manager.dart';
import 'speech_recognizer.dart';

/// Vosk-based offline ASR engine for Hindi, Indian English, Telugu, and Gujarati.
/// Uses `vosk_flutter` plugin for on-device 16kHz Kaldi inference.
class VoskRecognizerEngine implements SpeechRecognizer {
  final LanguageConfig config;
  final ModelManager _modelManager = ModelManager();

  Model? _model;
  Recognizer? _recognizer;
  bool _isLoaded = false;
  final StreamController<String> _streamController =
      StreamController<String>.broadcast();

  VoskRecognizerEngine(this.config);

  @override
  String get languageCode => config.code;

  @override
  String get engineName => config.engineDisplayName;

  bool get isLoaded => _isLoaded;

  @override
  Future<bool> isModelAvailable() async {
    return _modelManager.isModelAvailable(config);
  }

  @override
  Future<void> loadModel() async {
    try {
      final available = await isModelAvailable();
      if (!available) {
        debugPrint(
            '[VoskEngine] Model not found locally for ${config.code}. Running in standby/demo mode.');
        _isLoaded = false;
        return;
      }

      // vosk_flutter is a native plugin for Android/iOS target devices
      if (kIsWeb || (!Platform.isAndroid && !Platform.isIOS)) {
        debugPrint(
            '[VoskEngine] Target is non-mobile host (${kIsWeb ? "Web" : Platform.operatingSystem}). Running in standby/demo mode.');
        _isLoaded = false;
        return;
      }

      final modelDir = await _modelManager.getModelDirectory(config);
      if (modelDir == null) return;
      try {
        final vosk = VoskFlutterPlugin.instance();
        _model = await vosk.createModel(modelDir.path);
        _recognizer = await vosk.createRecognizer(
          model: _model!,
          sampleRate: 16000,
        );
        _isLoaded = true;
        debugPrint('[VoskEngine] Successfully loaded model for ${config.displayName}');
      } catch (e) {
        debugPrint('[VoskEngine] Native plugin not available on current platform: $e. Falling back to demo mode.');
        _isLoaded = false;
      }
    } catch (e, stack) {
      debugPrint('[VoskEngine] Error loading Vosk model for ${config.code}: $e\n$stack');
      _isLoaded = false;
    }
  }

  @override
  Stream<String> acceptAudioChunk(Uint8List data) {
    if (_recognizer == null || !_isLoaded) {
      // Fallback empty stream if recognizer is not initialized
      return Stream.empty();
    }

    try {
      _recognizer!.acceptWaveformBytes(data).then((isFinal) async {
        if (isFinal) {
          final resJson = await _recognizer!.getResult();
          final text = _parseVoskResult(resJson);
          if (text.isNotEmpty) {
            _streamController.add(text);
          }
        } else {
          final partialJson = await _recognizer!.getPartialResult();
          final partialText = _parseVoskPartial(partialJson);
          if (partialText.isNotEmpty) {
            _streamController.add(partialText);
          }
        }
      });
    } catch (e) {
      debugPrint('[VoskEngine] Error feeding audio chunk: $e');
    }

    return _streamController.stream;
  }

  @override
  Future<String> transcribeFile(String path) async {
    final file = File(path);
    if (!await file.exists()) {
      return '';
    }

    if (_recognizer == null || !_isLoaded) {
      debugPrint('[VoskEngine] Model not loaded for ${config.code}.');
      return '';
    }

    try {
      final bytes = await file.readAsBytes();
      // Vosk accepts 16kHz 16-bit PCM chunks
      const chunkSize = 4096;
      final fullTextBuffer = StringBuffer();

      for (int i = 0; i < bytes.length; i += chunkSize) {
        final end = (i + chunkSize < bytes.length) ? i + chunkSize : bytes.length;
        final chunk = bytes.sublist(i, end);
        final isFinal = await _recognizer!.acceptWaveformBytes(chunk);
        if (isFinal) {
          final resJson = await _recognizer!.getResult();
          final text = _parseVoskResult(resJson);
          if (text.isNotEmpty) {
            fullTextBuffer.write('$text ');
          }
        }
      }

      final finalJson = await _recognizer!.getFinalResult();
      final text = _parseVoskResult(finalJson);
      if (text.isNotEmpty) {
        fullTextBuffer.write(text);
      }

      return fullTextBuffer.toString().trim();
    } catch (e) {
      debugPrint('[VoskEngine] Error transcribing file: $e');
      return '';
    }
  }

  String _parseVoskResult(String jsonStr) {
    try {
      final decoded = json.decode(jsonStr);
      return decoded['text'] ?? '';
    } catch (_) {
      return '';
    }
  }

  String _parseVoskPartial(String jsonStr) {
    try {
      final decoded = json.decode(jsonStr);
      return decoded['partial'] ?? '';
    } catch (_) {
      return '';
    }
  }

  @override
  void dispose() {
    _streamController.close();
    _recognizer?.dispose();
    _recognizer = null;
    _model = null;
    _isLoaded = false;
  }
}
