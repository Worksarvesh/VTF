/// Catalog of Bharatiya Nyaya Sanhita (BNS), 2023 offence sections.
/// Under Section 173 BNSS, all offence citations must cite BNS 2023 — NOT IPC.
library;

class BnsOffence {
  final String section;
  final String title;
  final String description;
  final List<String> englishKeywords;
  final List<String> hindiKeywords;
  final List<String> teluguKeywords;
  final List<String> gujaratiKeywords;
  final List<String> tamilKeywords;

  const BnsOffence({
    required this.section,
    required this.title,
    required this.description,
    required this.englishKeywords,
    required this.hindiKeywords,
    required this.teluguKeywords,
    required this.gujaratiKeywords,
    required this.tamilKeywords,
  });
}

class BnsCatalog {
  static const Map<String, BnsOffence> offences = {
    'snatching': BnsOffence(
      section: 'BNS 304',
      title: 'Snatching',
      description: 'Theft by snatching or suddenly grabbing property',
      englishKeywords: ['snatch', 'snatched', 'snatching', 'grabbed my chain', 'chain snatching'],
      hindiKeywords: ['छीन', 'छीना', 'झपट', 'झपट्टा', 'छीनकर', 'चेन स्नेचिंग', 'छीन लिया'],
      teluguKeywords: ['లాక్కున్నారు', 'లాక్కెళ్లారు', 'స్నాచింగ్', 'లాక్కుని', 'లాగారు'],
      gujaratiKeywords: ['આંચકી', 'આંચકી લીધો', 'ઝૂંટવી', 'ઝૂંટવી લીધો', 'સ્નેચિંગ'],
      tamilKeywords: ['பறித்து', 'பறித்துச் சென்றனர்', 'பறித்தனர்', 'ஸ்னாட்சிங்'],
    ),
    'theft': BnsOffence(
      section: 'BNS 303(2)',
      title: 'Theft',
      description: 'Theft of movable property without consent',
      englishKeywords: ['theft', 'stole', 'stolen', 'thief', 'stealing', 'taken away my', 'missing bike'],
      hindiKeywords: ['चोरी', 'चुरा', 'चुराया', 'चोरी हो गया', 'चोरी कर ली', 'गायब'],
      teluguKeywords: ['దొంగిలించారు', 'దొంగతనం', 'ఎత్తుకెళ్లారు', 'దొంగిలించబడింది'],
      gujaratiKeywords: ['ચોરી', 'ચોરાઈ', 'ચોરી કરી', 'ચોરાઈ ગઈ'],
      tamilKeywords: ['திருட்டு', 'திருடினர்', 'திருடிச் சென்றனர்', 'திருடப்பட்டது'],
    ),
    'robbery': BnsOffence(
      section: 'BNS 309',
      title: 'Robbery',
      description: 'Theft or extortion with threat of hurt or death',
      englishKeywords: ['robbery', 'robbed', 'looted', 'at knife point', 'at gun point', 'dacoity'],
      hindiKeywords: ['डकैती', 'लूट', 'लूटा', 'लूटपाट', 'चाकू दिखाकर लूटा'],
      teluguKeywords: ['దోపిడీ', 'దోచుకున్నారు', 'బెదిరించి దోచారు'],
      gujaratiKeywords: ['લૂંટ', 'લૂંટી લીધું', 'લૂંટફાટ'],
      tamilKeywords: ['கொள்ளை', 'கொள்ளையடித்தனர்', 'மிரட்டிப் பறித்தனர்'],
    ),
    'murder': BnsOffence(
      section: 'BNS 103(1)',
      title: 'Murder',
      description: 'Causing intentional death of a person',
      englishKeywords: ['murder', 'killed', 'murdered', 'killing', 'dead body', 'slayed'],
      hindiKeywords: ['हत्या', 'कत्ल', 'मार डाला', 'जान से मार दिया'],
      teluguKeywords: ['హత్య', 'చంపేశారు', 'హత్య చేశారు'],
      gujaratiKeywords: ['હત્યા', 'ખૂન', 'મારી નાખ્યા'],
      tamilKeywords: ['கொலை', 'கொன்றுவிட்டனர்', 'கொலை செய்தனர்'],
    ),
    'attempt_to_murder': BnsOffence(
      section: 'BNS 109',
      title: 'Attempt to Murder',
      description: 'Act done with intent to cause death',
      englishKeywords: ['attempt to murder', 'tried to kill', 'attempted to murder'],
      hindiKeywords: ['हत्या का प्रयास', 'जान से मारने की कोशिश'],
      teluguKeywords: ['హత్యాయత్నం', 'చంపడానికి ప్రయత్నించారు'],
      gujaratiKeywords: ['ખૂનનો પ્રયાસ', 'મારી નાખવાનો પ્રયત્ન'],
      tamilKeywords: ['கொலை முயற்சி', 'கொல்ல முயன்றனர்'],
    ),
    'cheating': BnsOffence(
      section: 'BNS 318',
      title: 'Cheating / Fraud',
      description: 'Deception fraudulently inducing delivery of property',
      englishKeywords: ['cheated', 'fraud', 'scam', 'defrauded', 'fake document', 'forgery', 'cheating'],
      hindiKeywords: ['धोखाधड़ी', 'धोखा', 'ठगी', 'फर्जी', 'जालसाजी', 'ठग लिया'],
      teluguKeywords: ['మోసం', 'మోసగించారు', 'నకిలీ', 'దగా'],
      gujaratiKeywords: ['છેતરપિંડી', 'છેતર્યા', 'ઠગાઈ', 'બોગસ'],
      tamilKeywords: ['மோசடி', 'ஏமாற்றினர்', 'போலி', 'ஏமாற்றிவிட்டனர்'],
    ),
    'hurt': BnsOffence(
      section: 'BNS 115(2)',
      title: 'Voluntarily Causing Hurt',
      description: 'Bodily pain, disease or infirmity intentionally caused',
      englishKeywords: ['assault', 'beaten', 'beat me', 'hit me', 'physical attack', 'injured', 'hurt'],
      hindiKeywords: ['मारपीट', 'चोट', 'पीटा', 'मारा', 'घायल', 'हमला किया'],
      teluguKeywords: ['దాడి', 'కొట్టారు', 'గాయపరిచారు', 'గాయం'],
      gujaratiKeywords: ['હુમલો', 'માર માર્યો', 'ઇજા', 'માર્યા'],
      tamilKeywords: ['தாக்குதல்', 'அடித்தனர்', 'தாக்கினர்', 'காயம்'],
    ),
    'criminal_intimidation': BnsOffence(
      section: 'BNS 351',
      title: 'Criminal Intimidation',
      description: 'Threat to person, reputation or property with intent to cause alarm',
      englishKeywords: ['threatened', 'threat to kill', 'intimidation', 'warning to kill', 'abused'],
      hindiKeywords: ['धमकी', 'जान से मारने की धमकी', 'धमकाया', 'गाली गलौज'],
      teluguKeywords: ['బెదిరింపు', 'చంపేస్తామని బెదిరించారు', 'బెదిరించారు'],
      gujaratiKeywords: ['ધમકી', 'જાનથી મારી નાખવાની ધમકી', 'ધમકાવ્યો'],
      tamilKeywords: ['மிரட்டல்', 'கொலை மிரட்டல்', 'மிரட்டினர்', 'பயமுறுத்தினர்'],
    ),
    'rape': BnsOffence(
      section: 'BNS 64',
      title: 'Rape',
      description: 'Sexual assault punishable under Section 64 BNS',
      englishKeywords: ['rape', 'sexual assault', 'molested'],
      hindiKeywords: ['बलात्कार', 'यौन उत्पीड़न', 'छेड़छाड़'],
      teluguKeywords: ['లైంగిక దాడి', 'అత్యాచారం'],
      gujaratiKeywords: ['બળાત્કાર', 'જાતીય સતામણી'],
      tamilKeywords: ['பாலியல் வன்கொடுமை', 'கற்பழிப்பு'],
    ),
    'kidnapping': BnsOffence(
      section: 'BNS 137',
      title: 'Kidnapping / Abduction',
      description: 'Taking away or enticing any person without lawful authority',
      englishKeywords: ['kidnap', 'kidnapped', 'abducted', 'missing child'],
      hindiKeywords: ['अपहरण', 'अगवा', 'गायब कर दिया'],
      teluguKeywords: ['కిడ్నాప్', 'అపహరణ', 'ఎత్తుకెళ్లారు'],
      gujaratiKeywords: ['અપહરણ', 'ઉઠાવી ગયા'],
      tamilKeywords: ['கடத்தல்', 'கடத்திச் சென்றனர்'],
    ),
    'burglary': BnsOffence(
      section: 'BNS 331',
      title: 'House-trespass / Burglary',
      description: 'Lurking house-trespass or house-breaking',
      englishKeywords: ['burglary', 'house break', 'broke into house', 'trespassing'],
      hindiKeywords: ['सेंधमारी', 'ताला तोड़कर', 'घर में घुसकर', 'अनाधिकार प्रवेश'],
      teluguKeywords: ['తాళం పగలగొట్టి', 'ఇంట్లోకి చొరబడి'],
      gujaratiKeywords: ['ઘરફોડ', 'તાળું તોડીને', 'ઘરમાં ઘૂસીને'],
      tamilKeywords: ['வீட்டுப் புகுந்து திருட்டு', 'பூட்டை உடைத்து'],
    ),
    'rash_driving': BnsOffence(
      section: 'BNS 281',
      title: 'Rash & Negligent Driving',
      description: 'Driving vehicle on public way rashly or negligently',
      englishKeywords: ['hit and run', 'rash driving', 'speeding car', 'overspeeding', 'accident'],
      hindiKeywords: ['तेज रफ्तार', 'टक्कर मारी', 'लापरवाही से वाहन', 'दुर्घटना'],
      teluguKeywords: ['వేగంగా వచ్చి ఢీకొట్టింది', 'ప్రమాదం', 'ర్యాష్ డ్రైవింగ్'],
      gujaratiKeywords: ['અકસ્માત', 'બેદરકારીપૂર્વક ડ્રાઇવિંગ', 'ટક્કર મારી'],
      tamilKeywords: ['விபத்து', 'அதிவேகமாக வந்து மோதியது'],
    ),
    'cyber_fraud': BnsOffence(
      section: 'BNS 318(4) r/w Sec 66D IT Act',
      title: 'Cyber Cheating & Identity Fraud',
      description: 'Cheating by personation using computer resource',
      englishKeywords: ['cyber fraud', 'otp scam', 'online fraud', 'phishing', 'hacked', 'bank fraud'],
      hindiKeywords: ['साइबर धोखाधड़ी', 'ओटीपी फ्रॉड', 'ऑनलाइन ठगी', 'बैंक खाता खाली'],
      teluguKeywords: ['సైబర్ మోసం', 'ఓటీపీ మోసం', 'ఆన్‌లైన్ ఫ్రాడ్'],
      gujaratiKeywords: ['સાયબર ફ્રોડ', 'ઓટીપી સ્કેમ', 'ઓનલાઇન છેતરપિંડી'],
      tamilKeywords: ['சைபர் மோசடி', 'ஆன்லைன் மோசடி', 'வங்கி கணக்கு'],
    ),
  };

  /// Matches transcript against BNS offences for any language.
  /// Returns a map with 'sections' (e.g. "BNS 304, BNS 351") and 'nature' (e.g. "Snatching, Criminal Intimidation").
  static Map<String, String> matchOffences(String text) {
    if (text.trim().isEmpty) {
      return {'sections': 'BNS 303(2)', 'nature': 'Theft'};
    }

    final lowerText = text.toLowerCase();
    final matchedSections = <String>{};
    final matchedTitles = <String>{};

    for (final entry in offences.entries) {
      final offence = entry.value;
      bool matched = false;

      // Check all multilingual keywords
      final allKeywords = [
        ...offence.englishKeywords,
        ...offence.hindiKeywords,
        ...offence.teluguKeywords,
        ...offence.gujaratiKeywords,
        ...offence.tamilKeywords,
      ];

      for (final kw in allKeywords) {
        if (lowerText.contains(kw.toLowerCase())) {
          matched = true;
          break;
        }
      }

      if (matched) {
        matchedSections.add(offence.section);
        matchedTitles.add(offence.title);
      }
    }

    if (matchedSections.isEmpty) {
      // Default to theft if general complaint
      return {'sections': 'BNS 303(2)', 'nature': 'General Offence / Theft'};
    }

    return {
      'sections': matchedSections.join(', '),
      'nature': matchedTitles.join(', '),
    };
  }
}
