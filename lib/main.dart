import 'package:flutter/material.dart';
import 'screens/fir_form_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const VoiceToFirApp());
}

class VoiceToFirApp extends StatelessWidget {
  const VoiceToFirApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Voice-to-FIR (Section 173 BNSS)',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF102A43),
          primary: const Color(0xFF0D47A1),
          secondary: const Color(0xFFB71C1C),
        ),
        fontFamily: 'Roboto',
        inputDecorationTheme: const InputDecorationTheme(
          border: OutlineInputBorder(),
          filled: true,
          fillColor: Colors.white,
        ),
      ),
      home: const FirFormScreen(),
    );
  }
}
