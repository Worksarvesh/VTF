import 'package:flutter_test/flutter_test.dart';
import 'package:voice_to_fir/extractor/demo_data.dart';
import 'package:voice_to_fir/extractor/rule_extractor.dart';

void main() {
  group('RuleExtractor Multilingual Extraction Tests', () {
    test('Indic numerals normalize correctly to ASCII digits', () {
      expect(RuleExtractor.normalizeIndicNumerals('९८७६५४३२१०'), equals('9876543210'));
      expect(RuleExtractor.normalizeIndicNumerals('౯౮౭౬౫౪౩౨౧౦'), equals('9876543210'));
      expect(RuleExtractor.normalizeIndicNumerals('૯૮૭૬૫૪૩૨૧૦'), equals('9876543210'));
      expect(RuleExtractor.normalizeIndicNumerals('௯௮௭௬௫௪௩௨௧௦'), equals('9876543210'));
    });

    test('Indian English demo complaint extraction', () {
      final demo = DemoData.getComplaint('en-in');
      final report = RuleExtractor.extractFields(demo.transcript, langCode: 'en-in');

      expect(report.complainantName, equals('Ramesh Kumar'));
      expect(report.gender, equals('Male'));
      expect(report.fatherOrHusbandName, equals('Suresh Kumar'));
      expect(report.occupation, equals('Software Engineer'));
      expect(report.address, equals('Flat 402, Green Valley Apartments, Banjara Hills, Hyderabad'));
      expect(report.phone, equals('9876543210'));
      expect(report.dateOfOccurrence, equals('10th September 2024'));
      expect(report.timeOfOccurrence, equals('8:30 PM'));
      expect(report.placeOfOccurrence, equals('near Rajiv Gandhi Circle'));
      expect(report.actAndSections, contains('BNS 304'));
      expect(report.actAndSections, contains('BNS 351'));
    });

    test('Hindi demo complaint extraction', () {
      final demo = DemoData.getComplaint('hi');
      final report = RuleExtractor.extractFields(demo.transcript, langCode: 'hi');

      expect(report.complainantName, equals('रमेश शर्मा'));
      expect(report.gender, equals('पुरुष'));
      expect(report.fatherOrHusbandName, equals('सुरेश शर्मा'));
      expect(report.occupation, equals('शिक्षक'));
      expect(report.address, equals('मकान नंबर 12, गांधी नगर, जयपुर'));
      expect(report.phone, equals('9876543210'));
      expect(report.dateOfOccurrence, equals('10 सितंबर 2024'));
      expect(report.timeOfOccurrence, equals('शाम 8:30 बजे'));
      expect(report.placeOfOccurrence, equals('रेलवे स्टेशन के पास'));
      expect(report.actAndSections, contains('BNS 303(2)'));
      expect(report.actAndSections, contains('BNS 351'));
    });

    test('Telugu demo complaint extraction', () {
      final demo = DemoData.getComplaint('te');
      final report = RuleExtractor.extractFields(demo.transcript, langCode: 'te');

      expect(report.complainantName, equals('వెంకటేశ్వర రావు'));
      expect(report.gender, equals('పురుషుడు'));
      expect(report.fatherOrHusbandName, equals('సుబ్బారావు'));
      expect(report.occupation, equals('వ్యాపారి'));
      expect(report.address, equals('ఇంటి నెం 4-50, గాంధీ రోడ్డు, విజయవాడ'));
      expect(report.phone, equals('9876543210'));
      expect(report.dateOfOccurrence, equals('10 సెప్టెంబర్ 2024'));
      expect(report.timeOfOccurrence, equals('రాత్రి 8:30 గంటలకు'));
      expect(report.placeOfOccurrence, equals('బస్టాండ్ సమీపంలో'));
      expect(report.actAndSections, contains('BNS 303(2)'));
      expect(report.actAndSections, contains('BNS 351'));
    });

    test('Gujarati demo complaint extraction', () {
      final demo = DemoData.getComplaint('gu');
      final report = RuleExtractor.extractFields(demo.transcript, langCode: 'gu');

      expect(report.complainantName, equals('પ્રવીણભાઈ પટેલ'));
      expect(report.gender, equals('પુરુષ'));
      expect(report.fatherOrHusbandName, equals('મોહનભાઈ પટેલ'));
      expect(report.occupation, equals('વેપારી'));
      expect(report.address, equals('15 શાંતિનિકેતન સોસાયટી, સરખેજ રોડ, અમદાવાદ'));
      expect(report.phone, equals('9876543210'));
      expect(report.dateOfOccurrence, equals('10 સપ્ટેમ્બર 2024'));
      expect(report.timeOfOccurrence, equals('સાંજે 8:30 વાગ્યે'));
      expect(report.placeOfOccurrence, equals('એસટી બસ સ્ટેન્ડ પાસે'));
      expect(report.actAndSections, contains('BNS 304'));
      expect(report.actAndSections, contains('BNS 351'));
    });

    test('Tamil demo complaint extraction', () {
      final demo = DemoData.getComplaint('ta');
      final report = RuleExtractor.extractFields(demo.transcript, langCode: 'ta');

      expect(report.complainantName, equals('ரமேஷ் குமார்'));
      expect(report.gender, equals('ஆண்'));
      expect(report.fatherOrHusbandName, equals('முருகேசன்'));
      expect(report.occupation, equals('மென்பொருள் பொறியாளர்'));
      expect(report.address, equals('எண் 24, அண்ணா நகர், சென்னை'));
      expect(report.phone, equals('9876543210'));
      expect(report.dateOfOccurrence, equals('10 செப்டம்பர் 2024'));
      expect(report.timeOfOccurrence, equals('இரவு 8:30 மணிக்கு'));
      expect(report.placeOfOccurrence, equals('பேருந்து நிலையம் அருகில்'));
      expect(report.actAndSections, contains('BNS 303(2)'));
      expect(report.actAndSections, contains('BNS 351'));
    });
  });
}
