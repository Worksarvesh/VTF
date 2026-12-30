import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:voice_to_fir/screens/fir_form_screen.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('FirFormScreen renders official FORM-IF1 UI and controls',
      (WidgetTester tester) async {
    // Provide sufficient screen bounds for the form
    tester.view.physicalSize = const Size(1080, 2400);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(() => tester.view.resetPhysicalSize());

    await tester.pumpWidget(
      const MaterialApp(
        home: FirFormScreen(),
      ),
    );
    await tester.pumpAndSettle();

    // Verify AppBar Title & Section 173 BNSS subtitle
    expect(find.text('Voice-to-FIR System'), findsOneWidget);
    expect(find.textContaining('Section 173 BNSS'), findsWidgets);

    // Verify Language dropdown and Vosk engine badge for default (en-in)
    expect(find.text('Spoken Language:'), findsOneWidget);
    expect(find.textContaining('Engine: Vosk ASR'), findsOneWidget);

    // Verify Audio Recording & Demo buttons
    expect(find.text('Run Demo Simulation'), findsOneWidget);
    expect(find.text('Record Statement (Mic)'), findsOneWidget);

    // Verify FORM-IF1 Sections
    expect(find.textContaining('FORM-IF1 (Integrated Form)'), findsOneWidget);
    expect(find.text('Section 2(i)'), findsOneWidget);
    expect(find.text('Section 3(a)'), findsOneWidget);
    expect(find.text('Section 5(b)'), findsOneWidget);
    expect(find.text('Section 6'), findsOneWidget);
    expect(find.text('Section 12'), findsOneWidget);

    // Verify Action buttons
    expect(find.text('Submit FIR (Register)'), findsOneWidget);
    expect(find.text('Export / Print PDF'), findsOneWidget);
    expect(find.text('Export JSON'), findsOneWidget);
    expect(find.text('Reset Form'), findsOneWidget);
  });
}
