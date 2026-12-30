import 'package:flutter/material.dart';
import '../asr/model_manager.dart';
import '../config.dart';

/// Modal dialog allowing the user to download an offline ASR model with live progress.
class ModelDownloadDialog extends StatefulWidget {
  final LanguageConfig config;
  final VoidCallback onDownloadSuccess;

  const ModelDownloadDialog({
    super.key,
    required this.config,
    required this.onDownloadSuccess,
  });

  @override
  State<ModelDownloadDialog> createState() => _ModelDownloadDialogState();
}

class _ModelDownloadDialogState extends State<ModelDownloadDialog> {
  final ModelManager _modelManager = ModelManager();
  bool _isDownloading = false;
  double _progress = 0.0;
  String _statusText = 'Ready to download model for offline use.';
  String? _errorMessage;

  Future<void> _startDownload() async {
    setState(() {
      _isDownloading = true;
      _errorMessage = null;
      _statusText = 'Connecting to model repository...';
    });

    final success = await _modelManager.downloadAndExtractModel(
      widget.config,
      onProgress: (progress, status) {
        if (mounted) {
          setState(() {
            _progress = progress;
            _statusText = status;
          });
        }
      },
    );

    if (mounted) {
      setState(() {
        _isDownloading = false;
      });

      if (success) {
        widget.onDownloadSuccess();
        Navigator.of(context).pop();
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              '${widget.config.displayName} offline model is ready!',
            ),
            backgroundColor: Colors.green.shade700,
          ),
        );
      } else {
        setState(() {
          _errorMessage = 'Download failed. Check connection or retry.';
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final sizeMb = (widget.config.estimatedSizeBytes / (1024 * 1024)).toStringAsFixed(1);

    return AlertDialog(
      title: Row(
        children: [
          const Icon(Icons.download_for_offline, color: Color(0xFF0D47A1)),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              'Offline Model: ${widget.config.displayName}',
              style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
          ),
        ],
      ),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Engine: ${widget.config.engineDisplayName}',
            style: const TextStyle(fontWeight: FontWeight.w600),
          ),
          const SizedBox(height: 4),
          Text('Model: ${widget.config.modelName} (~$sizeMb MB)'),
          const SizedBox(height: 12),
          Text(
            'Once downloaded, speech recognition runs 100% offline with no internet access required.',
            style: TextStyle(fontSize: 12, color: Colors.grey.shade700),
          ),
          const SizedBox(height: 16),
          if (_isDownloading) ...[
            LinearProgressIndicator(
              value: _progress > 0 ? _progress : null,
              backgroundColor: Colors.grey.shade300,
              color: const Color(0xFF0D47A1),
            ),
            const SizedBox(height: 8),
            Text(
              _statusText,
              style: const TextStyle(fontSize: 12, fontStyle: FontStyle.italic),
            ),
          ] else if (_errorMessage != null) ...[
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: Colors.red.shade50,
                borderRadius: BorderRadius.circular(4),
                border: Border.all(color: Colors.red.shade300),
              ),
              child: Text(
                _errorMessage!,
                style: TextStyle(color: Colors.red.shade900, fontSize: 12),
              ),
            ),
          ] else ...[
            Text(
              _statusText,
              style: TextStyle(fontSize: 12, color: Colors.grey.shade800),
            ),
          ],
        ],
      ),
      actions: [
        TextButton(
          onPressed: _isDownloading ? null : () => Navigator.of(context).pop(),
          child: const Text('Cancel'),
        ),
        ElevatedButton.icon(
          onPressed: _isDownloading ? null : _startDownload,
          icon: const Icon(Icons.cloud_download, size: 18),
          label: Text(_isDownloading ? 'Downloading...' : 'Download (~$sizeMb MB)'),
          style: ElevatedButton.styleFrom(
            backgroundColor: const Color(0xFF0D47A1),
            foregroundColor: Colors.white,
          ),
        ),
      ],
    );
  }
}
