import 'dart:io';
import 'package:archive/archive.dart';
import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:path_provider/path_provider.dart';
import '../config.dart';

/// Manages on-device storage, download, and extraction of offline ASR models.
/// Ensures low storage overhead by cleaning temporary archives after extraction.
class ModelManager {
  static final ModelManager _instance = ModelManager._internal();
  factory ModelManager() => _instance;
  ModelManager._internal();

  final Dio _dio = Dio();

  /// Returns the base directory where offline models are stored on device.
  Future<Directory?> getModelsRootDirectory() async {
    if (kIsWeb) return null;
    try {
      final localModels = Directory('models');
      if (localModels.existsSync()) {
        return localModels;
      }
      final docsDir = await getApplicationDocumentsDirectory();
      final modelsDir = Directory('${docsDir.path}/voice_to_fir_models');
      if (!await modelsDir.exists()) {
        await modelsDir.create(recursive: true);
      }
      return modelsDir;
    } catch (_) {
      return null;
    }
  }

  /// Returns the target directory for a specific language model.
  Future<Directory?> getModelDirectory(LanguageConfig config) async {
    if (kIsWeb) return null;
    final localDir = Directory('models/${config.localFolderName}');
    if (localDir.existsSync()) {
      return localDir;
    }
    final root = await getModelsRootDirectory();
    if (root == null) return null;
    return Directory('${root.path}/${config.localFolderName}');
  }

  /// Checks whether model weights exist on device.
  Future<bool> isModelAvailable(LanguageConfig config) async {
    if (kIsWeb) return false;
    try {
      final localDir = Directory('models/${config.localFolderName}');
      if (localDir.existsSync()) {
        final entities = localDir.listSync(recursive: false);
        if (entities.isNotEmpty) return true;
      }
      final modelDir = await getModelDirectory(config);
      if (modelDir == null || !await modelDir.exists()) {
        return false;
      }
      final entities = modelDir.listSync(recursive: false);
      return entities.isNotEmpty;
    } catch (e) {
      return false;
    }
  }

  /// Downloads and unpacks the offline model with progress callbacks.
  Future<bool> downloadAndExtractModel(
    LanguageConfig config, {
    void Function(double progress, String status)? onProgress,
  }) async {
    if (kIsWeb) {
      onProgress?.call(0.0, 'In-browser offline inference is not supported on Web. Use Android or Safe Demo Mode.');
      return false;
    }
    try {
      final root = await getModelsRootDirectory();
      if (root == null) return false;
      final targetDir = await getModelDirectory(config);
      if (targetDir == null) return false;
      final isZip = config.downloadUrl.endsWith('.zip');
      final tempFilePath = '${root.path}/temp_${config.code}_${DateTime.now().millisecondsSinceEpoch}${isZip ? '.zip' : '.bin'}';

      onProgress?.call(0.05, 'Starting download of ${config.modelName}...');

      // 1. Download archive with Dio progress tracking
      await _dio.download(
        config.downloadUrl,
        tempFilePath,
        onReceiveProgress: (received, total) {
          if (total > 0) {
            final progress = 0.05 + (received / total) * 0.75; // 5% to 80%
            final mbReceived = (received / (1024 * 1024)).toStringAsFixed(1);
            final mbTotal = (total / (1024 * 1024)).toStringAsFixed(1);
            onProgress?.call(
              progress,
              'Downloading: $mbReceived MB / $mbTotal MB (${(progress * 100).toInt()}%)',
            );
          }
        },
      );

      final tempFile = File(tempFilePath);
      if (!await tempFile.exists()) {
        throw Exception('Downloaded file not found at $tempFilePath');
      }

      // 2. Extract or move file
      if (isZip) {
        onProgress?.call(0.82, 'Unpacking offline model archive...');
        await compute(_extractZipArchive, {
          'zipPath': tempFilePath,
          'targetPath': targetDir.path,
          'localFolderName': config.localFolderName,
        });

        // 3. Delete temporary zip to conserve disk space (4GB RAM / 64GB storage target)
        if (await tempFile.exists()) {
          await tempFile.delete();
        }
      } else {
        // Single binary (e.g. GGML IndicWhisper .bin)
        if (!await targetDir.exists()) {
          await targetDir.create(recursive: true);
        }
        final destFile = File('${targetDir.path}/${config.modelName}');
        await tempFile.rename(destFile.path);
      }

      onProgress?.call(1.0, 'Model ready for offline speech recognition');
      return true;
    } catch (e, stack) {
      debugPrint('Failed to download/extract model ${config.code}: $e\n$stack');
      onProgress?.call(0.0, 'Download failed: $e');
      return false;
    }
  }

  /// Worker function executed in isolate to unpack zip without UI stutter.
  static void _extractZipArchive(Map<String, String> args) {
    final zipPath = args['zipPath']!;
    final targetPath = args['targetPath']!;
    final expectedFolder = args['localFolderName']!;

    final bytes = File(zipPath).readAsBytesSync();
    final archive = ZipDecoder().decodeBytes(bytes);

    final targetDir = Directory(targetPath);
    if (!targetDir.existsSync()) {
      targetDir.createSync(recursive: true);
    }

    for (final file in archive) {
      final filename = file.name;
      if (file.isFile) {
        final data = file.content as List<int>;
        // Strip top-level folder if archive contains folder
        String relativePath = filename;
        if (relativePath.startsWith('$expectedFolder/')) {
          relativePath = relativePath.substring(expectedFolder.length + 1);
        }

        final outFile = File('$targetPath/$relativePath');
        outFile.parent.createSync(recursive: true);
        outFile.writeAsBytesSync(data);
      } else {
        String relativePath = filename;
        if (relativePath.startsWith('$expectedFolder/')) {
          relativePath = relativePath.substring(expectedFolder.length + 1);
        }
        if (relativePath.isNotEmpty) {
          Directory('$targetPath/$relativePath').createSync(recursive: true);
        }
      }
    }
  }
}
