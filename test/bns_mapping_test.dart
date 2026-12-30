import 'package:flutter_test/flutter_test.dart';
import 'package:voice_to_fir/extractor/bns_sections.dart';

void main() {
  group('BNS 2023 Offence Catalog & Legal Mapping Tests', () {
    test('All offences cite BNS 2023 and zero IPC references exist', () {
      expect(BnsCatalog.offences.isNotEmpty, isTrue);

      for (final entry in BnsCatalog.offences.entries) {
        final offence = entry.value;
        // Strict assertion: section must start with 'BNS '
        expect(
          offence.section.startsWith('BNS '),
          isTrue,
          reason: 'Offence ${entry.key} section (${offence.section}) must start with BNS',
        );

        // Strict assertion: no occurrence of 'IPC' in section or title
        expect(
          offence.section.contains('IPC'),
          isFalse,
          reason: 'Section ${offence.section} must NOT cite IPC',
        );
        expect(
          offence.title.contains('IPC'),
          isFalse,
          reason: 'Title ${offence.title} must NOT cite IPC',
        );
      }
    });

    test('Key offence sections match BNSS/BNS 2023 statutory definitions', () {
      expect(BnsCatalog.offences['snatching']?.section, equals('BNS 304'));
      expect(BnsCatalog.offences['theft']?.section, equals('BNS 303(2)'));
      expect(BnsCatalog.offences['robbery']?.section, equals('BNS 309'));
      expect(BnsCatalog.offences['murder']?.section, equals('BNS 103(1)'));
      expect(BnsCatalog.offences['cheating']?.section, equals('BNS 318'));
      expect(BnsCatalog.offences['hurt']?.section, equals('BNS 115(2)'));
      expect(BnsCatalog.offences['criminal_intimidation']?.section, equals('BNS 351'));
      expect(BnsCatalog.offences['rape']?.section, equals('BNS 64'));
      expect(BnsCatalog.offences['kidnapping']?.section, equals('BNS 137'));
      expect(BnsCatalog.offences['burglary']?.section, equals('BNS 331'));
      expect(BnsCatalog.offences['rash_driving']?.section, equals('BNS 281'));
    });

    test('Keyword offence matching resolves correctly across languages', () {
      // English snatching
      final enSnatch = BnsCatalog.matchOffences('Two persons snatched my gold chain and threatened me');
      expect(enSnatch['sections'], contains('BNS 304'));
      expect(enSnatch['sections'], contains('BNS 351'));

      // Hindi theft
      final hiTheft = BnsCatalog.matchOffences('मेरा मोबाइल चोरी हो गया और धमकी दी');
      expect(hiTheft['sections'], contains('BNS 303(2)'));
      expect(hiTheft['sections'], contains('BNS 351'));

      // Telugu theft
      final teTheft = BnsCatalog.matchOffences('నా బైక్ దొంగిలించారు మరియు బెదిరించారు');
      expect(teTheft['sections'], contains('BNS 303(2)'));
      expect(teTheft['sections'], contains('BNS 351'));

      // Gujarati snatching
      final guSnatch = BnsCatalog.matchOffences('સોનાનો ચેન આંચકી લીધો અને ધમકી આપી');
      expect(guSnatch['sections'], contains('BNS 304'));
      expect(guSnatch['sections'], contains('BNS 351'));

      // Tamil theft
      final taTheft = BnsCatalog.matchOffences('கைபேசியை திருடிச் சென்றனர் மற்றும் மிரட்டினர்');
      expect(taTheft['sections'], contains('BNS 303(2)'));
      expect(taTheft['sections'], contains('BNS 351'));
    });
  });
}
