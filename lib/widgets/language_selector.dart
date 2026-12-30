import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import '../config.dart';
import 'model_download_dialog.dart';

/// Top control bar widget displaying:
/// - Language dropdown (5 languages)
/// - Engine badge (Vosk / IndicWhisper)
/// - Status chip (Ready / Listening / Model Loaded / Demo Mode)
/// - Offline model download button
class LanguageSelectorBar extends StatelessWidget {
  final String selectedLanguageCode;
  final ValueChanged<String> onLanguageChanged;
  final bool isModelAvailable;
  final bool isListening;
  final bool isDemoStreaming;
  final VoidCallback onModelStatusRefreshed;

  const LanguageSelectorBar({
    super.key,
    required this.selectedLanguageCode,
    required this.onLanguageChanged,
    required this.isModelAvailable,
    required this.isListening,
    required this.isDemoStreaming,
    required this.onModelStatusRefreshed,
  });

  @override
  Widget build(BuildContext context) {
    final currentConfig = AppConfig.getLanguage(selectedLanguageCode);

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(10),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.06),
            blurRadius: 6,
            offset: const Offset(0, 2),
          ),
        ],
        border: Border.all(color: Colors.grey.shade300),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.language, color: Color(0xFF0D47A1), size: 22),
              const SizedBox(width: 8),
              const Text(
                'Spoken Language:',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  decoration: BoxDecoration(
                    color: Colors.grey.shade50,
                    borderRadius: BorderRadius.circular(6),
                    border: Border.all(color: Colors.grey.shade400),
                  ),
                  child: DropdownButtonHideUnderline(
                    child: DropdownButton<String>(
                      value: selectedLanguageCode,
                      isExpanded: true,
                      items: AppConfig.supportedLanguages.map((lang) {
                        return DropdownMenuItem<String>(
                          value: lang.code,
                          child: Text(
                            '${lang.displayName} (${lang.nativeName})',
                            style: const TextStyle(fontWeight: FontWeight.w500),
                          ),
                        );
                      }).toList(),
                      onChanged: (val) {
                        if (val != null) {
                          onLanguageChanged(val);
                        }
                      },
                    ),
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 6,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              // Engine Badge
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(
                  color: currentConfig.engineType == AsrEngineType.vosk
                      ? const Color(0xFFE3F2FD)
                      : const Color(0xFFEDE7F6),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(
                    color: currentConfig.engineType == AsrEngineType.vosk
                        ? const Color(0xFF1976D2)
                        : const Color(0xFF673AB7),
                  ),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(
                      currentConfig.engineType == AsrEngineType.vosk
                          ? Icons.memory
                          : Icons.auto_awesome,
                      size: 14,
                      color: currentConfig.engineType == AsrEngineType.vosk
                          ? const Color(0xFF0D47A1)
                          : const Color(0xFF4A148C),
                    ),
                    const SizedBox(width: 4),
                    Text(
                      'Engine: ${currentConfig.engineDisplayName}',
                      style: TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: currentConfig.engineType == AsrEngineType.vosk
                            ? const Color(0xFF0D47A1)
                            : const Color(0xFF4A148C),
                      ),
                    ),
                  ],
                ),
              ),

              // Status Chip
              _buildStatusChip(),

              // Offline Model Status or Download Trigger
              if (kIsWeb) ...[
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.blue.shade50,
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: Colors.blue.shade400),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.laptop, size: 14, color: Colors.blue.shade800),
                      const SizedBox(width: 4),
                      Text(
                        'Web Mode: Safe Demo Active',
                        style: TextStyle(
                          fontSize: 11,
                          fontWeight: FontWeight.w600,
                          color: Colors.blue.shade900,
                        ),
                      ),
                    ],
                  ),
                ),
              ] else if (!isModelAvailable) ...[
                OutlinedButton.icon(
                  onPressed: () {
                    showDialog(
                      context: context,
                      builder: (ctx) => ModelDownloadDialog(
                        config: currentConfig,
                        onDownloadSuccess: onModelStatusRefreshed,
                      ),
                    );
                  },
                  icon: const Icon(Icons.download, size: 14),
                  label: const Text(
                    'Download Offline Model',
                    style: TextStyle(fontSize: 11),
                  ),
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                    visualDensity: VisualDensity.compact,
                    foregroundColor: const Color(0xFFC62828),
                    side: const BorderSide(color: Color(0xFFC62828)),
                  ),
                ),
              ] else ...[
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.green.shade50,
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: Colors.green.shade600),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(Icons.check_circle, size: 14, color: Colors.green.shade800),
                      const SizedBox(width: 4),
                      Text(
                        'Model On-Device',
                        style: TextStyle(
                          fontSize: 11,
                          fontWeight: FontWeight.w600,
                          color: Colors.green.shade900,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatusChip() {
    Color bg;
    Color border;
    Color text;
    IconData icon;
    String label;

    if (isListening) {
      bg = Colors.red.shade50;
      border = Colors.red.shade700;
      text = Colors.red.shade900;
      icon = Icons.mic;
      label = 'Listening Live...';
    } else if (isDemoStreaming) {
      bg = Colors.amber.shade50;
      border = Colors.amber.shade700;
      text = Colors.amber.shade900;
      icon = Icons.play_arrow;
      label = 'Demo Simulation Running';
    } else if (isModelAvailable) {
      bg = Colors.green.shade50;
      border = Colors.green.shade700;
      text = Colors.green.shade900;
      icon = Icons.radio_button_checked;
      label = 'Engine Ready (Offline)';
    } else {
      bg = Colors.orange.shade50;
      border = Colors.orange.shade700;
      text = Colors.orange.shade900;
      icon = Icons.info_outline;
      label = 'Safe Demo Mode Active';
    }

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: border),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: text),
          const SizedBox(width: 4),
          Text(
            label,
            style: TextStyle(
              fontSize: 12,
              fontWeight: FontWeight.bold,
              color: text,
            ),
          ),
        ],
      ),
    );
  }
}
