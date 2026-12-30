import 'dart:async';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:record/record.dart';

import '../asr/recognizer_factory.dart';
import '../extractor/demo_data.dart';
import '../extractor/rule_extractor.dart';
import '../models/fir_model.dart';
import '../services/pdf_export_service.dart';
import '../widgets/fir_field_editor.dart';
import '../widgets/language_selector.dart';
import '../widgets/waveform_visualizer.dart';

/// Main FIR Screen implementing:
/// 1. Top Language / Engine bar
/// 2. Live Audio capture & Waveform visualization
/// 3. Safe Demo Mode simulation (types out word-by-word)
/// 4. FORM-IF1 auto-fill & editor (Section 173 BNSS)
/// 5. Submit, Print/PDF, Export JSON, and Reset actions
class FirFormScreen extends StatefulWidget {
  const FirFormScreen({super.key});

  @override
  State<FirFormScreen> createState() => _FirFormScreenState();
}

class _FirFormScreenState extends State<FirFormScreen> {
  final RecognizerFactory _factory = RecognizerFactory();
  final AudioRecorder _audioRecorder = AudioRecorder();

  String _selectedLanguageCode = 'en-in';
  bool _isModelAvailable = false;
  bool _isListening = false;
  bool _isDemoStreaming = false;
  String _liveTranscript = '';
  Timer? _demoTimer;
  String? _recordedAudioPath;

  late FirReport _firReport;

  @override
  void initState() {
    super.initState();
    _firReport = FirReport();
    _checkModelStatus();
  }

  @override
  void dispose() {
    _demoTimer?.cancel();
    _audioRecorder.dispose();
    _factory.dispose();
    super.dispose();
  }

  Future<void> _checkModelStatus() async {
    final available = await _factory.isModelAvailable(_selectedLanguageCode);
    if (mounted) {
      setState(() {
        _isModelAvailable = available;
      });
    }
  }

  Future<void> _handleLanguageChanged(String newCode) async {
    if (_isDemoStreaming) {
      _demoTimer?.cancel();
      _isDemoStreaming = false;
    }
    if (_isListening) {
      await _stopListening();
    }

    setState(() {
      _selectedLanguageCode = newCode;
    });

    await _factory.switchLanguage(newCode);
    await _checkModelStatus();
  }

  // --- Live Microphone Recording ---

  Future<void> _startListening() async {
    final status = await Permission.microphone.request();
    if (status != PermissionStatus.granted) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Microphone permission is required for live voice recording.'),
            backgroundColor: Colors.red,
          ),
        );
      }
      return;
    }

    try {
      final tempDir = await getTemporaryDirectory();
      _recordedAudioPath =
          '${tempDir.path}/live_complaint_${DateTime.now().millisecondsSinceEpoch}.wav';

      await _audioRecorder.start(
        const RecordConfig(
          encoder: AudioEncoder.wav,
          sampleRate: 16000,
          numChannels: 1,
        ),
        path: _recordedAudioPath!,
      );

      setState(() {
        _isListening = true;
        _liveTranscript = 'Listening to officer statement... (Speak now)';
      });
    } catch (e) {
      debugPrint('Error starting audio recording: $e');
    }
  }

  Future<void> _stopListening() async {
    if (!_isListening) return;

    try {
      final path = await _audioRecorder.stop();
      setState(() {
        _isListening = false;
      });

      if (path != null && File(path).existsSync()) {
        final engine = _factory.getRecognizer(_selectedLanguageCode);
        final transcribed = await engine.transcribeFile(path);

        if (transcribed.isNotEmpty) {
          setState(() {
            _liveTranscript = transcribed;
            _firReport = RuleExtractor.extractFields(
              transcribed,
              langCode: _selectedLanguageCode,
            );
          });
        } else {
          // If offline model was not yet downloaded, seamlessly notify and offer demo mode
          setState(() {
            _liveTranscript =
                'Audio recorded successfully ($path). Offline ASR model not yet present for live transcription — use "Run Demo Simulation" or download the model.';
          });
        }
      }
    } catch (e) {
      debugPrint('Error stopping audio recording: $e');
      setState(() {
        _isListening = false;
      });
    }
  }

  // --- Safe Demo Simulation (Streaming Typewriter) ---

  void _runDemoSimulation() {
    if (_isListening) {
      _stopListening();
    }
    _demoTimer?.cancel();

    final complaint = DemoData.getComplaint(_selectedLanguageCode);
    final words = complaint.transcript.split(' ');
    int currentIndex = 0;

    setState(() {
      _isDemoStreaming = true;
      _liveTranscript = '';
      _firReport.clear();
    });

    // Stream words every 120ms to simulate realistic streaming ASR
    _demoTimer = Timer.periodic(const Duration(milliseconds: 120), (timer) {
      if (currentIndex < words.length) {
        currentIndex++;
        final partial = words.sublist(0, currentIndex).join(' ');

        if (mounted) {
          setState(() {
            _liveTranscript = partial;
            // Continuously auto-populate extracted fields in real-time
            _firReport = RuleExtractor.extractFields(
              partial,
              langCode: _selectedLanguageCode,
            );
          });
        }
      } else {
        timer.cancel();
        if (mounted) {
          setState(() {
            _isDemoStreaming = false;
            // Final pass
            _firReport = RuleExtractor.extractFields(
              complaint.transcript,
              langCode: _selectedLanguageCode,
            );
          });
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text(
                '${complaint.languageName} complaint parsed & FORM-IF1 auto-filled under Section 173 BNSS!',
              ),
              backgroundColor: const Color(0xFF1B5E20),
            ),
          );
        }
      }
    });
  }

  // --- Action Handlers ---

  void _submitFir() {
    // Validate required fields
    if (_firReport.complainantName.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Please enter or verify the Complainant Name (6a) before submitting.'),
          backgroundColor: Colors.orange,
        ),
      );
      return;
    }

    _firReport.dateTimeFiled = DateTime.now().toIso8601String();

    // Mock print to console / structured logging
    debugPrint('========================================');
    debugPrint('OFFICIAL FIR SUBMITTED UNDER SEC 173 BNSS');
    debugPrint(_firReport.toJson());
    debugPrint('========================================');

    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Row(
          children: [
            Icon(Icons.check_circle, color: Colors.green, size: 28),
            SizedBox(width: 8),
            Text('FIR Registered Successfully'),
          ],
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('FIR No: ${_firReport.firNumber}',
                style: const TextStyle(fontWeight: FontWeight.bold)),
            Text('Police Station: ${_firReport.policeStation}'),
            Text('Act & Sections: ${_firReport.actAndSections}'),
            Text('Complainant: ${_firReport.complainantName}'),
            const SizedBox(height: 12),
            const Text(
              'Complaint has been officially recorded under Section 173 BNSS, 2023.',
              style: TextStyle(fontSize: 12, color: Colors.grey),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(),
            child: const Text('OK'),
          ),
          ElevatedButton.icon(
            onPressed: () {
              Navigator.of(ctx).pop();
              _exportPdf();
            },
            icon: const Icon(Icons.print, size: 16),
            label: const Text('Print Official FIR'),
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF0D47A1),
              foregroundColor: Colors.white,
            ),
          ),
        ],
      ),
    );
  }

  void _exportPdf() async {
    try {
      await PdfExportService.printOrExport(_firReport);
    } catch (e) {
      debugPrint('Error generating PDF: $e');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Error generating PDF: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  void _exportJson() {
    final jsonStr = _firReport.toJson();
    Clipboard.setData(ClipboardData(text: jsonStr));

    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Row(
          children: [
            Icon(Icons.data_object, color: Color(0xFF0D47A1)),
            SizedBox(width: 8),
            Text('Export FIR JSON'),
          ],
        ),
        content: SizedBox(
          width: double.maxFinite,
          child: SingleChildScrollView(
            child: SelectableText(
              jsonStr,
              style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(),
            child: const Text('Close'),
          ),
          ElevatedButton.icon(
            onPressed: () {
              Navigator.of(ctx).pop();
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(
                  content: Text('FIR JSON copied to clipboard!'),
                  backgroundColor: Colors.green,
                ),
              );
            },
            icon: const Icon(Icons.copy, size: 16),
            label: const Text('Copied to Clipboard'),
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF0D47A1),
              foregroundColor: Colors.white,
            ),
          ),
        ],
      ),
    );
  }

  void _resetForm() {
    setState(() {
      _firReport.clear();
      _liveTranscript = '';
    });
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('FORM-IF1 cleared.')),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF0F4F8),
      appBar: AppBar(
        backgroundColor: const Color(0xFF102A43),
        foregroundColor: Colors.white,
        elevation: 2,
        title: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(4),
              decoration: BoxDecoration(
                color: const Color(0xFFFFD700),
                borderRadius: BorderRadius.circular(4),
              ),
              child: const Icon(Icons.security, color: Color(0xFF102A43), size: 20),
            ),
            const SizedBox(width: 10),
            const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Voice-to-FIR System',
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                ),
                Text(
                  'Section 173 BNSS | Offline Multi-Language Engine',
                  style: TextStyle(fontSize: 11, color: Color(0xFFBCCCDC)),
                ),
              ],
            ),
          ],
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // 1. Language & Engine Bar
            LanguageSelectorBar(
              selectedLanguageCode: _selectedLanguageCode,
              onLanguageChanged: _handleLanguageChanged,
              isModelAvailable: _isModelAvailable,
              isListening: _isListening,
              isDemoStreaming: _isDemoStreaming,
              onModelStatusRefreshed: _checkModelStatus,
            ),
            const SizedBox(height: 16),

            // 2. Audio Capture & Waveform Visualizer Card
            _buildAudioCaptureCard(),
            const SizedBox(height: 16),

            // 3. Official FORM-IF1 Field Editor
            FirFieldEditor(
              fir: _firReport,
              onFieldChanged: () => setState(() {}),
            ),
            const SizedBox(height: 20),

            // 4. Action Buttons Bar
            _buildActionButtonsBar(),
            const SizedBox(height: 32),
          ],
        ),
      ),
    );
  }

  Widget _buildAudioCaptureCard() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.grey.shade300),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.04),
            blurRadius: 6,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              const Icon(Icons.mic_none, color: Color(0xFF0D47A1), size: 22),
              const SizedBox(width: 8),
              const Text(
                'Live Speech Recording & Transcript',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
              ),
              const Spacer(),
              // Demo Mode Button
              ElevatedButton.icon(
                onPressed: _isDemoStreaming ? null : _runDemoSimulation,
                icon: const Icon(Icons.play_circle_fill, size: 18),
                label: const Text('Run Demo Simulation'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFFE65100),
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),

          // Waveform Visualizer
          WaveformVisualizer(isRecording: _isListening || _isDemoStreaming),
          const SizedBox(height: 12),

          // Live Transcript Container
          Container(
            height: 80,
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: const Color(0xFFF8FAFC),
              borderRadius: BorderRadius.circular(6),
              border: Border.all(color: Colors.grey.shade300),
            ),
            child: SingleChildScrollView(
              reverse: true,
              child: Text(
                _liveTranscript.isNotEmpty
                    ? _liveTranscript
                    : 'Spoken complaint transcript will appear here in real time...',
                style: TextStyle(
                  fontSize: 13,
                  color: _liveTranscript.isNotEmpty
                      ? Colors.black87
                      : Colors.grey.shade500,
                  fontStyle: _liveTranscript.isNotEmpty
                      ? FontStyle.normal
                      : FontStyle.italic,
                  height: 1.4,
                ),
              ),
            ),
          ),
          const SizedBox(height: 12),

          // Record / Stop Buttons
          Row(
            children: [
              Expanded(
                child: ElevatedButton.icon(
                  onPressed: _isDemoStreaming
                      ? null
                      : (_isListening ? _stopListening : _startListening),
                  icon: Icon(_isListening ? Icons.stop : Icons.mic, size: 20),
                  label: Text(_isListening ? 'Stop & Transcribe' : 'Record Statement (Mic)'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor:
                        _isListening ? Colors.red.shade800 : const Color(0xFF0D47A1),
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(vertical: 12),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildActionButtonsBar() {
    return Wrap(
      spacing: 12,
      runSpacing: 10,
      alignment: WrapAlignment.end,
      children: [
        OutlinedButton.icon(
          onPressed: _resetForm,
          icon: const Icon(Icons.refresh, size: 18),
          label: const Text('Reset Form'),
          style: OutlinedButton.styleFrom(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          ),
        ),
        OutlinedButton.icon(
          onPressed: _exportJson,
          icon: const Icon(Icons.code, size: 18),
          label: const Text('Export JSON'),
          style: OutlinedButton.styleFrom(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          ),
        ),
        ElevatedButton.icon(
          onPressed: _exportPdf,
          icon: const Icon(Icons.picture_as_pdf, size: 18),
          label: const Text('Export / Print PDF'),
          style: ElevatedButton.styleFrom(
            backgroundColor: const Color(0xFF263238),
            foregroundColor: Colors.white,
            padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 12),
          ),
        ),
        ElevatedButton.icon(
          onPressed: _submitFir,
          icon: const Icon(Icons.verified, size: 18),
          label: const Text('Submit FIR (Register)'),
          style: ElevatedButton.styleFrom(
            backgroundColor: const Color(0xFF1B5E20),
            foregroundColor: Colors.white,
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
          ),
        ),
      ],
    );
  }
}
