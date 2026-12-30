import '../models/fir_model.dart';
import 'bns_sections.dart';

/// Multilingual rule-based and regex field extractor for FORM-IF1.
/// Operates 100% offline without any external LLM or cloud API call.
class RuleExtractor {
  /// Converts Devanagari, Telugu, Gujarati, and Tamil numerals to standard ASCII digits 0-9.
  static String normalizeIndicNumerals(String text) {
    final devanagari = ['०', '१', '२', '३', '४', '५', '६', '७', '८', '९'];
    final telugu = ['౦', '౧', '౨', '౩', '౪', '౫', '౬', '౭', '౮', '౯'];
    final gujarati = ['૦', '૧', '૨', '૩', '૪', '૫', '૬', '૭', '૮', '૯'];
    final tamil = ['௦', '௧', '௨', '௩', '௪', '௫', '௬', '௭', '௮', '௯'];

    var result = text;
    for (int i = 0; i < 10; i++) {
      result = result.replaceAll(devanagari[i], i.toString());
      result = result.replaceAll(telugu[i], i.toString());
      result = result.replaceAll(gujarati[i], i.toString());
      result = result.replaceAll(tamil[i], i.toString());
    }
    return result;
  }

  /// Extracts all FORM-IF1 fields from a spoken transcript.
  static FirReport extractFields(String rawTranscript, {String langCode = 'en-in'}) {
    final transcript = normalizeIndicNumerals(rawTranscript.trim());
    final report = FirReport(firContents: transcript);

    if (transcript.isEmpty) {
      return report;
    }

    report.phone = _extractPhone(transcript);
    report.gender = _extractGender(transcript);
    report.complainantName = _extractName(transcript);
    report.fatherOrHusbandName = _extractFatherOrHusband(transcript);
    report.occupation = _extractOccupation(transcript);
    report.address = _extractAddress(transcript);
    report.dateOfOccurrence = _extractDate(transcript);
    report.timeOfOccurrence = _extractTime(transcript);
    report.placeOfOccurrence = _extractPlace(transcript);

    // BNS Sections & Nature of Offence
    final bnsResult = BnsCatalog.matchOffences(transcript);
    report.actAndSections = bnsResult['sections'] ?? 'BNS 303(2)';
    report.natureOfOffence = bnsResult['nature'] ?? 'Theft';

    return report;
  }

  // --- Field Extractors ---

  static String _extractPhone(String text) {
    // Matches 10-digit Indian phone numbers optionally prefixed with +91, 91, or 0
    final phoneRegex = RegExp(r'(?:(?:\+91|91|0)[\s-]?)?([6-9]\d{9})\b');
    final match = phoneRegex.firstMatch(text);
    return match != null ? match.group(1)! : '';
  }

  static String _extractGender(String text) {
    final lower = text.toLowerCase();
    if (RegExp(r'\b(male|man)\b').hasMatch(lower) ||
        text.contains('पुरुष') ||
        text.contains('పురుషుడు') ||
        text.contains('પુરુષ') ||
        text.contains('ஆண்')) {
      if (text.contains('పురుషుడు')) return 'పురుషుడు';
      if (text.contains('पुरुष')) return 'पुरुष';
      if (text.contains('પુરુષ')) return 'પુરુષ';
      if (text.contains('ஆண்')) return 'ஆண்';
      return 'Male';
    }
    if (RegExp(r'\b(female|woman)\b').hasMatch(lower) ||
        text.contains('महिला') ||
        text.contains('स्त्री') ||
        text.contains('స్త్రీ') ||
        text.contains('સ્ત્રી') ||
        text.contains('பெண்')) {
      if (text.contains('స్త్రీ')) return 'స్త్రీ';
      if (text.contains('महिला')) return 'महिला';
      if (text.contains('સ્ત્રી')) return 'સ્ત્રી';
      if (text.contains('பெண்')) return 'பெண்';
      return 'Female';
    }
    return '';
  }

  static String _extractName(String text) {
    // English
    final enMatch = RegExp(
      r'(?:my name is|i am|myself)\s+([A-Za-z\s]+?)(?:,|\.|\band\b|\bmale\b|\bfemale\b|\bworking\b|\bson\b|\bdaughter\b|\bwife\b|s\/o|d\/o|w\/o|\bresiding\b)',
      caseSensitive: false,
    ).firstMatch(text);
    if (enMatch != null) return enMatch.group(1)!.trim();

    // Hindi
    final hiMatch = RegExp(
      r'(?:मेरा नाम|मैं)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:हूँ|हूं|है|,|\.|\bपुरुष\b|\bमहिला\b|\bपिता\b)',
    ).firstMatch(text);
    if (hiMatch != null) return hiMatch.group(1)!.trim();

    // Telugu
    final teMatch = RegExp(
      r'(?:నా పేరు|నేను)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:,|\.|\bపురుషుడు\b|\bస్త్రీ\b|\bతండ్రి\b)',
    ).firstMatch(text);
    if (teMatch != null) return teMatch.group(1)!.trim();

    // Gujarati
    final guMatch = RegExp(
      r'(?:મારું નામ|હું)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:છે|,|\.|\bપુરુષ\b|\bસ્ત્રી\b|\bપિતાનું\b)',
    ).firstMatch(text);
    if (guMatch != null) return guMatch.group(1)!.trim();

    // Tamil
    final taMatch = RegExp(
      r'(?:என் பெயர்|நான்)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:,|\.|\bஆண்\b|\bபெண்\b|\bதந்தை\b)',
    ).firstMatch(text);
    if (taMatch != null) return taMatch.group(1)!.trim();

    return '';
  }

  static String _extractFatherOrHusband(String text) {
    // English
    final enMatch = RegExp(
      r'(?:son of|father(?:' "'" r's)?\s+name\s+is|father\s+name|s\/o|husband(?:' "'" r's)?\s+name\s+is|w\/o|d\/o)\s+([A-Za-z\s]+?)(?:,|\.|\bworking\b|\bresiding\b|\band\b)',
      caseSensitive: false,
    ).firstMatch(text);
    if (enMatch != null) return enMatch.group(1)!.trim();

    // Hindi
    final hiMatch = RegExp(
      r'(?:पिता का नाम|पति का नाम|पुत्र|सुपुत्र)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:है|,|\.|मैं|रहने|निवासी)',
    ).firstMatch(text);
    if (hiMatch != null) return hiMatch.group(1)!.trim();

    // Telugu
    final teMatch = RegExp(
      r'(?:తండ్రి పేరు|భర్త పేరు)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:,|\.|\bనేను\b|\bవ్యాపారిని\b)',
    ).firstMatch(text);
    if (teMatch != null) return teMatch.group(1)!.trim();

    // Gujarati
    final guMatch = RegExp(
      r'(?:પિતાનું નામ|પતિનું નામ)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:છે|,|\.|\bહું\b|\bવેપારી\b)',
    ).firstMatch(text);
    if (guMatch != null) return guMatch.group(1)!.trim();

    // Tamil
    final taMatch = RegExp(
      r'(?:தந்தை பெயர்|கணவர் பெயர்)\s+([^\s,।]+(?:\s+[^\s,।]+)?)\s*(?:,|\.|\bநான்\b)',
    ).firstMatch(text);
    if (taMatch != null) return taMatch.group(1)!.trim();

    return '';
  }

  static String _extractOccupation(String text) {
    // Generic keywords lookup first for standardized title case
    final occupations = {
      'software engineer': 'Software Engineer',
      'engineer': 'Engineer',
      'teacher': 'Teacher',
      'businessman': 'Businessman',
      'shopkeeper': 'Shopkeeper',
      'driver': 'Driver',
      'farmer': 'Farmer',
      'student': 'Student',
      'doctor': 'Doctor',
      'lawyer': 'Lawyer',
      // Hindi
      'शिक्षक': 'शिक्षक',
      'व्यापारी': 'व्यापारी',
      'दुकानदार': 'दुकानदार',
      'छात्र': 'छात्र',
      'किसान': 'किसान',
      'इंजीनियर': 'इंजीनियर',
      // Telugu
      'వ్యాపారిని': 'వ్యాపారి',
      'వ్యాపారి': 'వ్యాపారి',
      'ఉపాధ్యాయుడు': 'ఉపాధ్యాయుడు',
      'రైతు': 'రైతు',
      'విద్యార్థి': 'విద్యార్థి',
      'ఉద్యోగి': 'ఉద్యోగి',
      // Gujarati
      'વેપારી': 'વેપારી',
      'શિક્ષક': 'શિક્ષક',
      'ખેડૂત': 'ખેડૂત',
      'વિદ્યાર્થી': 'વિદ્યાર્થી',
      // Tamil
      'மென்பொருள் பொறியாளர்': 'மென்பொருள் பொறியாளர்',
      'பொறியாளர்': 'பொறியாளர்',
      'ஆசிரியர்': 'ஆசிரியர்',
      'வியாபாரி': 'வியாபாரி',
      'விவசாயி': 'விவசாயி',
      'மாணவர்': 'மாணவர்',
    };

    final lower = text.toLowerCase();
    for (final entry in occupations.entries) {
      if (lower.contains(entry.key.toLowerCase())) {
        return entry.value;
      }
    }

    // English regex fallback
    final enMatch = RegExp(
      r'(?:working as (?:a|an)?|occupation is|profession is)\s+([A-Za-z\s]+?)(?:,|\.|\bresiding\b|\baddress\b|\bmy\b)',
      caseSensitive: false,
    ).firstMatch(text);
    if (enMatch != null) return enMatch.group(1)!.trim();

    return '';
  }

  static String _extractAddress(String text) {
    // English
    final enMatch = RegExp(
      r'(?:residing at|address is|resident of)\s+(.+?)(?:\.\s*My mobile|\.\s*My phone|,?\s*My mobile|,?\s*My phone|\.\s*On|\.\s*Date)',
      caseSensitive: false,
    ).firstMatch(text);
    if (enMatch != null) return enMatch.group(1)!.trim();

    // Hindi
    final hiMatch = RegExp(
      r'(?:मेरा पता|पता|निवासी)\s+(.+?)(?:है।?\s*मेरा फोन|है।?\s*दिनांक|है|,?\s*मेरा फोन)',
    ).firstMatch(text);
    if (hiMatch != null) return hiMatch.group(1)!.trim();

    // Telugu
    final teMatch = RegExp(
      r'(?:నా చిరునామా|చిరునామా|నివాసం)\s+(.+?)(?:\.\s*నా ఫోన్|\.\s*\d|,?\s*నా ఫోన్)',
    ).firstMatch(text);
    if (teMatch != null) return teMatch.group(1)!.trim();

    // Gujarati
    final guMatch = RegExp(
      r'(?:મારું સરનામું|સરનામું|રહેવાસી)\s+(.+?)(?:છે।?\s*મારો મોબાઈલ|છે।?\s*તારીખ|છે|,?\s*મારો મોબાઈલ)',
    ).firstMatch(text);
    if (guMatch != null) return guMatch.group(1)!.trim();

    // Tamil
    final taMatch = RegExp(
      r'(?:என் முகவரி|முகவரி|வசிப்பவர்)\s+(.+?)(?:\.\s*என் தொலைபேசி|\.\s*\d|,?\s*என் தொலைபேசி)',
    ).firstMatch(text);
    if (taMatch != null) return taMatch.group(1)!.trim();

    return '';
  }

  static String _extractDate(String text) {
    // Matches expressions like:
    // "10th September 2024", "10 सितंबर 2024", "10 సెప్టెంబర్ 2024", "10 સપ્ટેમ્બર 2024", "10 செப்டம்பர் 2024", "10-09-2024"
    final dateRegex = RegExp(
      r'(\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December|सितंबर|సెప్టెంబర్|સપ્ટેમ્બર|செப்டம்பர்)\s+\d{4}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
      caseSensitive: false,
    );
    final match = dateRegex.firstMatch(text);
    return match != null ? match.group(1)!.trim() : '';
  }

  static String _extractTime(String text) {
    // English: 8:30 PM, 8:30 am
    final enMatch = RegExp(
      r'(\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm))',
    ).firstMatch(text);
    if (enMatch != null) return enMatch.group(1)!.trim();

    // Hindi: शाम 8:30 बजे, रात 9 बजे, दोपहर 2 बजे
    final hiMatch = RegExp(
      r'((?:सुबह|दोपहर|शाम|रात)\s*\d{1,2}(?::\d{2})?\s*बजे)',
    ).firstMatch(text);
    if (hiMatch != null) return hiMatch.group(1)!.trim();

    // Telugu: రాత్రి 8:30 గంటలకు, ఉదయం 9 గంటలకు
    final teMatch = RegExp(
      r'((?:ఉదయం|మధ్యాహ్నం|సాయంత్రం|రాత్రి)\s*\d{1,2}(?::\d{2})?\s*గంటలకు)',
    ).firstMatch(text);
    if (teMatch != null) return teMatch.group(1)!.trim();

    // Gujarati: સાંજે 8:30 વાગ્યે, સવારે 9 વાગ્યે
    final guMatch = RegExp(
      r'((?:સવારે|બપોરે|સાંજે|રાત્રે)\s*\d{1,2}(?::\d{2})?\s*વાગ્યે)',
    ).firstMatch(text);
    if (guMatch != null) return guMatch.group(1)!.trim();

    // Tamil: இரவு 8:30 மணிக்கு, காலை 9 மணிக்கு
    final taMatch = RegExp(
      r'((?:காலை|மதியம்|மாலை|இரவு)\s*\d{1,2}(?::\d{2})?\s*மணிக்கு)',
    ).firstMatch(text);
    if (taMatch != null) return taMatch.group(1)!.trim();

    return '';
  }

  static String _extractPlace(String text) {
    // English: near Rajiv Gandhi Circle, at Station Road
    final enMatch = RegExp(
      r'((?:near|at|around)\s+[A-Za-z0-9\s]+?(?:Circle|Road|Street|Station|Nagar|Colony|Cross|Junction|Market|Bus Stand|Square|Shop))(?:\s*,\s*while|\s*,\s*two|\s*\.|\s*when)',
      caseSensitive: false,
    ).firstMatch(text);
    if (enMatch != null) return enMatch.group(1)!.trim();

    // Hindi: रेलवे स्टेशन के पास, गांधी चौक के पास
    final hiMatch = RegExp(
      r'([^\s,।]+(?:\s+[^\s,।]+){0,4}\s*के पास)',
    ).firstMatch(text);
    if (hiMatch != null) return hiMatch.group(1)!.trim();

    // Telugu: బస్టాండ్ సమీపంలో, గాంధీ సర్కిల్ సమీపంలో
    final teMatch = RegExp(
      r'([^\s,।]+(?:\s+[^\s,।]+){0,4}\s*సమీపంలో)',
    ).firstMatch(text);
    if (teMatch != null) return teMatch.group(1)!.trim();

    // Gujarati: એસટી બસ સ્ટેન્ડ પાસે, સ્ટેશન પાસે
    final guMatch = RegExp(
      r'([^\s,।]+(?:\s+[^\s,।]+){0,4}\s*પાસે)',
    ).firstMatch(text);
    if (guMatch != null) return guMatch.group(1)!.trim();

    // Tamil: பேருந்து நிலையம் அருகில்
    final taMatch = RegExp(
      r'([^\s,।]+(?:\s+[^\s,।]+){0,4}\s*அருகில்)',
    ).firstMatch(text);
    if (taMatch != null) return taMatch.group(1)!.trim();

    return '';
  }
}
