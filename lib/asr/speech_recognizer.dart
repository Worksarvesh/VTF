import 'dart:typed_data';

/// Common SpeechRecognizer interface for on-device offline ASR engines.
/// Provides a unified API for Vosk, IndicWhisper (whisper.cpp), or any future engine
/// (e.g. Marathi, Bengali, Kannada) without restructuring the application.
abstract class SpeechRecognizer {
  /// Language code (e.g. 'hi', 'en-in', 'te', 'gu', 'ta')
  String get languageCode;

  /// Human-readable engine name (e.g. 'Vosk ASR', 'IndicWhisper (whisper.cpp GGML)')
  String get engineName;

  /// Loads the offline model weights into memory.
  Future<void> loadModel();

  /// Consumes a raw PCM audio chunk and yields partial/final transcript strings.
  Stream<String> acceptAudioChunk(Uint8List data);

  /// Batch transcribes an offline audio file (e.g., recorded .wav).
  Future<String> transcribeFile(String path);

  /// Checks whether model weights are downloaded and present in local storage.
  Future<bool> isModelAvailable();

  /// Releases model memory and native resources.
  void dispose();
}
