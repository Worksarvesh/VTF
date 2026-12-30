import 'package:flutter_test/flutter_test.dart';
import 'package:voice_to_fir/asr/recognizer_factory.dart';
import 'package:voice_to_fir/asr/vosk_engine.dart';
import 'package:voice_to_fir/asr/whisper_engine.dart';
import 'package:voice_to_fir/config.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  group('RecognizerFactory Dynamic Engine Switching Tests', () {
    final factory = RecognizerFactory();

    test('Maps Hindi, English, Telugu, and Gujarati to VoskRecognizerEngine', () {
      final hiEngine = factory.getRecognizer('hi');
      expect(hiEngine, isA<VoskRecognizerEngine>());
      expect(hiEngine.engineName, equals('Vosk ASR'));

      final enEngine = factory.getRecognizer('en-in');
      expect(enEngine, isA<VoskRecognizerEngine>());
      expect(enEngine.engineName, equals('Vosk ASR'));

      final teEngine = factory.getRecognizer('te');
      expect(teEngine, isA<VoskRecognizerEngine>());
      expect(teEngine.engineName, equals('Vosk ASR'));

      final guEngine = factory.getRecognizer('gu');
      expect(guEngine, isA<VoskRecognizerEngine>());
      expect(guEngine.engineName, equals('Vosk ASR'));
    });

    test('Maps Tamil to WhisperRecognizerEngine with IndicWhisper GGML', () {
      final taEngine = factory.getRecognizer('ta');
      expect(taEngine, isA<WhisperRecognizerEngine>());
      expect(taEngine.engineName, equals('IndicWhisper (whisper.cpp GGML)'));
    });

    test('Extensibility check: all supported languages have valid configurations', () {
      for (final lang in AppConfig.supportedLanguages) {
        expect(lang.code.isNotEmpty, isTrue);
        expect(lang.displayName.isNotEmpty, isTrue);
        expect(lang.modelName.isNotEmpty, isTrue);
        expect(lang.downloadUrl.startsWith('https://'), isTrue);
        expect(lang.localFolderName.isNotEmpty, isTrue);
      }
    });

    test('Engine factory handles missing model files without crashing and falls back safely', () async {
      // Testing with un-downloaded language (e.g. Marathi)
      final engine = factory.getRecognizer('mr');
      expect(engine, isNotNull);

      // Calling loadModel on missing model files must NOT throw unhandled exceptions
      await expectLater(engine.loadModel(), completes);
    });
  });
}
