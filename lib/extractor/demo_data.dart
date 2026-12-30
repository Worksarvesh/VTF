/// Canned realistic police complaints per language for safe Demo Mode.
/// Includes transcripts, audio duration simulation, and expected extracted fields.
library;

class DemoComplaint {
  final String languageCode;
  final String languageName;
  final String transcript;
  final String expectedName;
  final String expectedGender;
  final String expectedFatherName;
  final String expectedOccupation;
  final String expectedAddress;
  final String expectedPhone;
  final String expectedDate;
  final String expectedTime;
  final String expectedPlace;
  final String expectedSections;
  final String expectedNature;

  const DemoComplaint({
    required this.languageCode,
    required this.languageName,
    required this.transcript,
    required this.expectedName,
    required this.expectedGender,
    required this.expectedFatherName,
    required this.expectedOccupation,
    required this.expectedAddress,
    required this.expectedPhone,
    required this.expectedDate,
    required this.expectedTime,
    required this.expectedPlace,
    required this.expectedSections,
    required this.expectedNature,
  });
}

class DemoData {
  static const Map<String, DemoComplaint> complaints = {
    'en-in': DemoComplaint(
      languageCode: 'en-in',
      languageName: 'Indian English',
      transcript:
          'My name is Ramesh Kumar, male, son of Suresh Kumar, working as a software engineer, residing at Flat 402, Green Valley Apartments, Banjara Hills, Hyderabad. My mobile number is 9876543210. On 10th September 2024 at around 8:30 PM, near Rajiv Gandhi Circle, while I was walking back from office, two unknown persons on a black motorcycle snatched my gold chain and iPhone 14. They threatened to kill me with a knife and sped away. Please register an FIR and take immediate action.',
      expectedName: 'Ramesh Kumar',
      expectedGender: 'Male',
      expectedFatherName: 'Suresh Kumar',
      expectedOccupation: 'Software Engineer',
      expectedAddress: 'Flat 402, Green Valley Apartments, Banjara Hills, Hyderabad',
      expectedPhone: '9876543210',
      expectedDate: '10th September 2024',
      expectedTime: '8:30 PM',
      expectedPlace: 'near Rajiv Gandhi Circle',
      expectedSections: 'BNS 304, BNS 351',
      expectedNature: 'Snatching, Criminal Intimidation',
    ),
    'hi': DemoComplaint(
      languageCode: 'hi',
      languageName: 'Hindi',
      transcript:
          'मेरा नाम रमेश शर्मा है, पुरुष, पिता का नाम सुरेश शर्मा, मैं एक शिक्षक हूँ, मेरा पता मकान नंबर 12, गांधी नगर, जयपुर है। मेरा फोन नंबर 9876543210 है। दिनांक 10 सितंबर 2024 को शाम 8:30 बजे, रेलवे स्टेशन के पास, जब मैं घर लौट रहा था, तब दो अज्ञात व्यक्तियों ने मेरा मोबाइल फोन चोरी कर लिया और मुझे जान से मारने की धमकी दी। कृपया उचित कार्रवाई करें।',
      expectedName: 'रमेश शर्मा',
      expectedGender: 'पुरुष',
      expectedFatherName: 'सुरेश शर्मा',
      expectedOccupation: 'शिक्षक',
      expectedAddress: 'मकान नंबर 12, गांधी नगर, जयपुर',
      expectedPhone: '9876543210',
      expectedDate: '10 सितंबर 2024',
      expectedTime: 'शाम 8:30 बजे',
      expectedPlace: 'रेलवे स्टेशन के पास',
      expectedSections: 'BNS 303(2), BNS 351',
      expectedNature: 'Theft, Criminal Intimidation',
    ),
    'te': DemoComplaint(
      languageCode: 'te',
      languageName: 'Telugu',
      transcript:
          'నా పేరు వెంకటేశ్వర రావు, పురుషుడు, తండ్రి పేరు సుబ్బారావు, నేను వ్యాపారిని, నా చిరునామా ఇంటి నెం 4-50, గాంధీ రోడ్డు, విజయవాడ. నా ఫోన్ నంబర్ 9876543210. 10 సెప్టెంబర్ 2024 నాడు రాత్రి 8:30 గంటలకు, బస్టాండ్ సమీపంలో, నేను వెళ్తుండగా ఇద్దరు వ్యక్తులు నా బైక్ దొంగిలించారు మరియు నన్ను బెదిరించారు. దయచేసి ఎఫ్‌ఐఆర్ నమోదు చేసి న్యాయం చేయండి.',
      expectedName: 'వెంకటేశ్వర రావు',
      expectedGender: 'పురుషుడు',
      expectedFatherName: 'సుబ్బారావు',
      expectedOccupation: 'వ్యాపారి',
      expectedAddress: 'ఇంటి నెం 4-50, గాంధీ రోడ్డు, విజయవాడ',
      expectedPhone: '9876543210',
      expectedDate: '10 సెప్టెంబర్ 2024',
      expectedTime: 'రాత్రి 8:30 గంటలకు',
      expectedPlace: 'బస్టాండ్ సమీపంలో',
      expectedSections: 'BNS 303(2), BNS 351',
      expectedNature: 'Theft, Criminal Intimidation',
    ),
    'gu': DemoComplaint(
      languageCode: 'gu',
      languageName: 'Gujarati',
      transcript:
          'મારું નામ પ્રવીણભાઈ પટેલ છે, પુરુષ, પિતાનું નામ મોહનભાઈ પટેલ, હું વેપારી છું, મારું સરનામું 15 શાંતિનિકેતન સોસાયટી, સરખેજ રોડ, અમદાવાદ છે. મારો મોબાઈલ નંબર 9876543210 છે. તારીખ 10 સપ્ટેમ્બર 2024 ના રોજ સાંજે 8:30 વાગ્યે, એસટી બસ સ્ટેન્ડ પાસે, બે અજાણ્યા શખ્સોએ મારો સોનાનો ચેન આંચકી લીધો અને છરી બતાવી ધમકી આપી. કૃપા કરીને એફઆઈઆર નોંધી તપાસ કરો.',
      expectedName: 'પ્રવીણભાઈ પટેલ',
      expectedGender: 'પુરુષ',
      expectedFatherName: 'મોહનભાઈ પટેલ',
      expectedOccupation: 'વેપારી',
      expectedAddress: '15 શાંતિનિકેતન સોસાયટી, સરખેજ રોડ, અમદાવાદ',
      expectedPhone: '9876543210',
      expectedDate: '10 સપ્ટેમ્બર 2024',
      expectedTime: 'સાંજે 8:30 વાગ્યે',
      expectedPlace: 'એસટી બસ સ્ટેન્ડ પાસે',
      expectedSections: 'BNS 304, BNS 351',
      expectedNature: 'Snatching, Criminal Intimidation',
    ),
    'ta': DemoComplaint(
      languageCode: 'ta',
      languageName: 'Tamil',
      transcript:
          'என் பெயர் ரமேஷ் குமார், ஆண், தந்தை பெயர் முருகேசன், நான் ஒரு மென்பொருள் பொறியாளர், என் முகவரி எண் 24, அண்ணா நகர், சென்னை. என் தொலைபேசி எண் 9876543210. 10 செப்டம்பர் 2024 அன்று இரவு 8:30 மணிக்கு, பேருந்து நிலையம் அருகில், இருசக்கர வாகனத்தில் வந்த இருவர் என் கைபேசியை திருடிச் சென்றனர் மற்றும் என்னை மிரட்டினர். தயவுசெய்து எஃப்ஐஆர் பதிவு செய்து நடவடிக்கை எடுக்கவும்.',
      expectedName: 'ரமேஷ் குமார்',
      expectedGender: 'ஆண்',
      expectedFatherName: 'முருகேசன்',
      expectedOccupation: 'மென்பொருள் பொறியாளர்',
      expectedAddress: 'எண் 24, அண்ணா நகர், சென்னை',
      expectedPhone: '9876543210',
      expectedDate: '10 செப்டம்பர் 2024',
      expectedTime: 'இரவு 8:30 மணிக்கு',
      expectedPlace: 'பேருந்து நிலையம் அருகில்',
      expectedSections: 'BNS 303(2), BNS 351',
      expectedNature: 'Theft, Criminal Intimidation',
    ),
  };

  static DemoComplaint getComplaint(String langCode) {
    return complaints[langCode] ?? complaints['en-in']!;
  }
}
