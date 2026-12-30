import 'dart:math' as math;
import 'package:flutter/material.dart';

/// Animated live waveform visualizer for speech recording and simulated streaming.
class WaveformVisualizer extends StatefulWidget {
  final bool isRecording;
  final Color activeColor;
  final Color idleColor;
  final int barCount;

  const WaveformVisualizer({
    super.key,
    required this.isRecording,
    this.activeColor = const Color(0xFFD32F2F),
    this.idleColor = const Color(0xFFB0BEC5),
    this.barCount = 32,
  });

  @override
  State<WaveformVisualizer> createState() => _WaveformVisualizerState();
}

class _WaveformVisualizerState extends State<WaveformVisualizer>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1000),
    );

    if (widget.isRecording) {
      _controller.repeat();
    }
  }

  @override
  void didUpdateWidget(covariant WaveformVisualizer oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.isRecording && !oldWidget.isRecording) {
      _controller.repeat();
    } else if (!widget.isRecording && oldWidget.isRecording) {
      _controller.stop();
      _controller.reset();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        return Container(
          height: 48,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          decoration: BoxDecoration(
            color: widget.isRecording
                ? const Color(0xFFFFF3E0)
                : const Color(0xFFECEFF1),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(
              color: widget.isRecording
                  ? const Color(0xFFFF9800)
                  : const Color(0xFFCFD8DC),
            ),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
            children: List.generate(widget.barCount, (index) {
              final progress = _controller.value;
              final wave = math.sin((index / widget.barCount * 4 * math.pi) + (progress * 2 * math.pi));
              final heightMultiplier = widget.isRecording
                  ? 0.2 + (0.8 * (0.5 + 0.5 * wave))
                  : 0.15;

              return Container(
                width: 3.5,
                height: 32 * heightMultiplier,
                decoration: BoxDecoration(
                  color: widget.isRecording ? widget.activeColor : widget.idleColor,
                  borderRadius: BorderRadius.circular(2),
                ),
              );
            }),
          ),
        );
      },
    );
  }
}
