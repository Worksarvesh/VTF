"""
Comprehensive Legal Database for Voice-to-FIR System
Consolidates 12 law sources:
1. BNS 2023 (Offences against body, property, public tranquility, state, documents)
2. BNS 114 to 136 (Hurt, Grievous Hurt, Assault)
3. Crime Against Women & Children (BNS 63-99)
4. Extortion, Robbery, Dacoity (BNS 308-317)
5. Kidnapping & Human Trafficking (BNS 137-146)
6. Abetment, Criminal Conspiracy, Attempt (BNS 45-62)
7. Motor Vehicles Act, 1988 (MV Act 181-198)
8. The Maharashtra Police Act (Sections 33-149A)
9. Theft & Snatching (BNS 303-307)
"""

import re

try:
    from . import law_search
except ImportError:
    import law_search

LEGAL_SECTIONS = [
    # -------------------------------------------------------------
    # 1. THEFT & SNATCHING (BNS 303 - 307)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "304",
        "sub_section": "",
        "title": "Snatching",
        "title_mr": "झपटमारी / हिसकावून पळवणे",
        "title_hi": "झपटमारी / स्नैचिंग",
        "ipc_equivalent": "New Section (Earlier charged under 379/390 IPC)",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 3 years and fine",
        "description": "Theft accomplished by suddenly or quickly or forcibly seizing, securing, grabbing or taking away from person or possession.",
        "keywords": [
            "snatch", "snatched", "snatching", "chain snatched", "bag snatching", "mobile snatched", "gold snatched",
            "छीन", "छीना", "झपट", "झपट्टा", "छीनकर", "चेन स्नेचिंग", "झपटा",
            "हिसकाव", "हिसकावून", "हिसकावले", "हिसकावली", "हिसकावला", "झपटमारी", "गळ्यातील चेन", "मोबाईल हिसकावला", "हिसका मारून पळाले",
            "આંચકી", "பறித்து"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "303(2)",
        "sub_section": "2",
        "title": "Theft",
        "title_mr": "चोरी",
        "title_hi": "चोरी",
        "ipc_equivalent": "IPC 379",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 3 years, or fine, or both, or community service",
        "description": "Dishonest removal of movable property out of possession of any person without consent.",
        "keywords": [
            "theft", "stole", "stolen", "thief", "stealing", "missing bike", "bike stolen", "car stolen", "missing phone",
            "चोरी", "चुरा", "चुराया", "चोरी हो गया", "गायब", "चोर",
            "चोरीला", "चोरी झाली", "चोरून नेले", "चोरट्याने पळवले", "दुचाकी चोरी", "मोबाईल चोरी", "माल चोरीला गेला",
            "దొంగతనం", "ચોરી", "திருட்டு"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "305",
        "sub_section": "",
        "title": "Theft in dwelling house, place of worship or transport",
        "title_mr": "घरात, प्रार्थनास्थळात किंवा वाहनात चोरी",
        "title_hi": "निवास गृह, पूजा स्थल या वाहन में चोरी",
        "ipc_equivalent": "IPC 380",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 7 years and fine",
        "description": "Theft committed in any building, tent or vessel used as human dwelling or place for worship or custody of property.",
        "keywords": [
            "theft in house", "temple theft", "theft in train", "theft in bus", "house theft",
            "घर में चोरी", "मंदिर में चोरी", "दुकान में चोरी", "पूजा स्थल में चोरी",
            "घरात चोरी", "मंदिरात चोरी", "फ्लॅटमध्ये चोरी", "दुकानात चोरी"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "306",
        "sub_section": "",
        "title": "Theft by clerk or servant of property in possession of master",
        "title_mr": "नोकर किंवा कारकूनाने केलेली चोरी",
        "title_hi": "लिपिक या सेवक द्वारा स्वामी के कब्जे की संपत्ति की चोरी",
        "ipc_equivalent": "IPC 381",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 7 years and fine",
        "description": "Theft committed by a person employed as a clerk or servant.",
        "keywords": [
            "servant theft", "maid theft", "employee theft", "driver stole",
            "नौकर ने चुराया", "कर्मचारी ने चोरी की", "ड्राइवर ने माल उड़ाया",
            "नोकराने चोरी केली", "घरकाम करणाऱ्या बाईने चोरले", "कर्मचाऱ्याने पैसे चोरले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "307",
        "sub_section": "",
        "title": "Theft after preparation made for causing death, hurt or restraint",
        "title_mr": "मृत्यू किंवा दुखापतीची तयारी करून केलेली चोरी",
        "title_hi": "मृत्यु या चोट पहुँचाने की तैयारी के बाद चोरी",
        "ipc_equivalent": "IPC 382",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Rigorous imprisonment up to 10 years and fine",
        "description": "Theft committed having made preparation for causing death, or hurt, or restraint.",
        "keywords": [
            "theft with weapon", "armed thief", "thief carrying knife", "armed burglary",
            "हथियार के साथ चोरी", "चाकू दिखाकर चोरी",
            "शस्त्रासह चोरी", "चाकू बाळगून चोरी", "हल्ला करण्याची तयारी करून चोरी"
        ]
    },

    # -------------------------------------------------------------
    # 2. EXTORTION, ROBBERY & DACOITY (BNS 308 - 317)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "308(2)",
        "sub_section": "2",
        "title": "Extortion",
        "title_mr": "खंडणी / जबरी वसुली",
        "title_hi": "जबरन वसूली / रंगदारी",
        "ipc_equivalent": "IPC 384",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 7 years, or fine, or both",
        "description": "Intentionally putting any person in fear of injury and dishonestly inducing delivery of property.",
        "keywords": [
            "extortion", "extorted", "ransom", "protection money", "hafta", "blackmail",
            "रंगदारी", "हफ्ता", "वसूली", "जबरन वसूली", "ब्लैकमेल",
            "खंडणी", "हप्ता मागीतला", "खंडणी मागितली", "पैसे उकळले", "धमकावून पैसे मागितले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "309(4)",
        "sub_section": "4",
        "title": "Robbery",
        "title_mr": "जबरी चोरी / लूट",
        "title_hi": "डकैती / लूटपाट",
        "ipc_equivalent": "IPC 392",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Rigorous imprisonment up to 10 years (14 years on highway) and fine",
        "description": "Theft or extortion where offender causes or attempts to cause death, hurt, or wrongful restraint.",
        "keywords": [
            "robbery", "robbed", "looted", "knife point", "gun point", "held at gunpoint",
            "लूट", "लूटा", "लूटपाट", "चाकू की नोक पर", "पिस्तौल दिखाकर",
            "जबरी चोरी", "लूटमार", "चाकूचा धाक दाखवून लुटले", "शस्त्राचा धाक दाखवून लुटले", "रस्त्यात अडवून लुटले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "310(2)",
        "sub_section": "2",
        "title": "Dacoity",
        "title_mr": "दरोडा",
        "title_hi": "डकैती",
        "ipc_equivalent": "IPC 395",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment for life, or rigorous imprisonment up to 10 years and fine",
        "description": "Robbery committed by five or more persons conjointly.",
        "keywords": [
            "dacoity", "gang robbery", "armed gang", "5 persons robbed", "dacoits",
            "डकैती", "गिरोह द्वारा लूट", "पाँच लोगों ने लूटा",
            "दरोडा", "दरोडेखोरांनी हल्ला केला", "टोळीने लुटले", "पाच जणांनी मिळून लुटले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "311",
        "sub_section": "",
        "title": "Robbery or dacoity with attempt to cause death or grievous hurt",
        "title_mr": "मृत्यू किंवा गंभीर दुखापत करण्याचा प्रयत्न करून दरोडा किंवा जबरी चोरी",
        "title_hi": "मृत्यु या घोर उपहति कारित करने के प्रयत्न के साथ लूट या डकैती",
        "ipc_equivalent": "IPC 397",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Rigorous imprisonment not less than 7 years",
        "description": "If at time of committing robbery or dacoity, offender uses any deadly weapon or causes grievous hurt.",
        "keywords": [
            "robbery stabbed", "deadly weapon robbery", "shot during robbery", "grievous hurt robbery",
            "लूट के दौरान चाकू मारा", "गोली चलाकर लूटा",
            "लुटताना वार केला", "दरोड्यात गंभीर जखमी केले", "जीवघेणा हल्ला करून लुटले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "316(2)",
        "sub_section": "2",
        "title": "Criminal breach of trust",
        "title_mr": "विश्वासघात (अमानत मे खयानत)",
        "title_hi": "आपराधिक विश्वासघात",
        "ipc_equivalent": "IPC 406",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 5 years, or fine, or both",
        "description": "Dishonest misappropriation or conversion to own use of entrusted property.",
        "keywords": [
            "breach of trust", "entrusted property", "embezzled", "misappropriated money",
            "विश्वासघात", "अमानत में खयानत", "रुपये हड़प लिए",
            "विश्वासघात केला", "दिलेले पैसे हडप केले", "सोपवलेला माल परस्पर विकला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "317(2)",
        "sub_section": "2",
        "title": "Dishonestly receiving stolen property",
        "title_mr": "चोरीचा माल स्वीकारणे / बाळगणे",
        "title_hi": "चुराई हुई संपत्ति को बेईमानी से प्राप्त करना",
        "ipc_equivalent": "IPC 411",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 3 years, or fine, or both",
        "description": "Dishonestly receiving or retaining stolen property knowing or having reason to believe it to be stolen.",
        "keywords": [
            "stolen property", "receiving stolen goods", "bought stolen phone",
            "चोरी का माल खरीदा", "चुराई हुई संपत्ति रखी",
            "चोरीचा माल विकत घेतला", "चोरीचा मुद्देमाल बाळगला"
        ]
    },

    # -------------------------------------------------------------
    # 3. CHEATING & FORGERY (BNS 318 - 344)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "318(4)",
        "sub_section": "4",
        "title": "Cheating and dishonestly inducing delivery of property",
        "title_mr": "फसवणूक (धोकाधडी)",
        "title_hi": "धोखाधड़ी / छल",
        "ipc_equivalent": "IPC 420",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 7 years and fine",
        "description": "Cheating and thereby dishonestly inducing person deceived to deliver property or make/alter valuable security.",
        "keywords": [
            "cheated", "fraud", "scam", "defrauded", "fake investment", "online scam", "cheating",
            "धोखाधड़ी", "धोखा", "ठगी", "फर्जीवाड़ा", "रुपये ठग लिए",
            "फसवणूक", "फसविले", "फसवणूक करून पैसे उकळले", "ऑनलाईन घोटाळा", "बनावट स्कीम"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "336(3)",
        "sub_section": "3",
        "title": "Forgery for purpose of cheating",
        "title_mr": "फसवणुकीसाठी बनावट दस्तऐवज बनवणे (बनावटगिरी)",
        "title_hi": "छल के प्रयोजन से कूटरचना / जालसाजी",
        "ipc_equivalent": "IPC 468",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 7 years and fine",
        "description": "Commits forgery, intending that document or electronic record shall be used for cheating.",
        "keywords": [
            "forgery", "fake document", "forged signature", "fake certificate", "counterfeit stamp",
            "जालसाजी", "फर्जी दस्तावेज", "नकली साइन", "फर्जी कागजात",
            "बनावट कागदपत्रे", "बनावट स्वाक्षरी", "खोटे दस्तऐवज तयार केले", "बनावट मुद्रांक"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "340(2)",
        "sub_section": "2",
        "title": "Using as genuine a forged document or electronic record",
        "title_mr": "बनावट कागदपत्रे खरी म्हणून वापरणे",
        "title_hi": "कूटरचित दस्तावेज को असली के रूप में उपयोग में लाना",
        "ipc_equivalent": "IPC 471",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Punished in same manner as if forged",
        "description": "Fraudulently or dishonestly uses as genuine any document known to be forged.",
        "keywords": [
            "used fake document", "submitted fake document", "fake id card",
            "फर्जी दस्तावेज का इस्तेमाल किया", "नकली बिल जमा किया",
            "बनावट कागदपत्रे खरी असल्याचे भासवून वापरली"
        ]
    },

    # -------------------------------------------------------------
    # 4. HURT, ASSAULT & CRIMINAL FORCE (BNS 114 - 136)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "115(2)",
        "sub_section": "2",
        "title": "Voluntarily causing hurt",
        "title_mr": "स्वेच्छेने दुखापत पोहोचवणे (मारहाण)",
        "title_hi": "स्वेच्छा से उपहति / मारपीट करना",
        "ipc_equivalent": "IPC 323",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 1 year, or fine up to Rs. 10,000, or both",
        "description": "Whoever does any act with intention of thereby causing hurt to any person.",
        "keywords": [
            "hurt", "beat", "beaten", "slapped", "punched", "kicked", "assaulted", "hit me",
            "मारपीट", "मारा", "पीटा", "थप्पड़ मारा", "चोट पहुँचाई",
            "मारहाण", "मारहाण केली", "चापट मारली", "बुक्यांनी मारले", "लाथाबुक्क्यांनी मारहाण", "जखमी केले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "117(2)",
        "sub_section": "2",
        "title": "Voluntarily causing grievous hurt",
        "title_mr": "गंभीर दुखापत पोहोचवणे",
        "title_hi": "स्वेच्छा से घोर उपहति कारित करना",
        "ipc_equivalent": "IPC 325",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 7 years and fine",
        "description": "Causing fracture, dislocation of bone/tooth, permanent privation of sight/hearing/limb, or severe bodily pain.",
        "keywords": [
            "grievous hurt", "fracture", "broken bone", "broken tooth", "head injury", "severe injury",
            "हड्डी टूट गई", "दांत तोड़ दिया", "सिर फोड़ दिया", "गंभीर चोट",
            "हाड मोडले", "डोके फोडले", "गंभीर दुखापत केली", "हातापायाचे फ्रॅक्चर", "गंभीर मार लागला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "118(1)",
        "sub_section": "1",
        "title": "Voluntarily causing hurt by dangerous weapons or means",
        "title_mr": "धोकादायक शस्त्राने दुखापत करणे",
        "title_hi": "खतरनाक हथियारों या साधनों द्वारा स्वेच्छा से उपहति",
        "ipc_equivalent": "IPC 324",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 3 years, or fine, or both",
        "description": "Causing hurt by instrument for shooting, stabbing, cutting, or fire, heated substance, poison, corrosive substance.",
        "keywords": [
            "knife attack", "stabbed with knife", "hit with iron rod", "sword attack", "stick attack",
            "चाकू मारा", "तलवार से हमला", "लोहे की रॉड से मारा", "लाठी से पीटा",
            "चाकूने वार केला", "लोखंडी रॉडने मारले", "तलवारीने वार", "काठीने मारहाण केली", "शस्त्राने जखमी केले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "118(2)",
        "sub_section": "2",
        "title": "Voluntarily causing grievous hurt by dangerous weapons",
        "title_mr": "धोकादायक शस्त्राने गंभीर दुखापत करणे",
        "title_hi": "खतरनाक हथियारों द्वारा घोर उपहति कारित करना",
        "ipc_equivalent": "IPC 326",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment for life, or imprisonment up to 10 years and fine",
        "description": "Causing grievous hurt by instrument for shooting, stabbing, cutting, or corrosive/explosive substance.",
        "keywords": [
            "stabbed severely", "sword grievous injury", "fracture with iron pipe",
            "चाकू से गंभीर घायल किया", "तलवार से हाथ काटा",
            "शस्त्राने गंभीर जखमी केले", "चाकू भोसकून गंभीर केले", "रॉडने डोके फोडून रक्तस्त्राव"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "121(1)",
        "sub_section": "1",
        "title": "Voluntarily causing hurt to deter public servant from duty",
        "title_mr": "सरकारी कामात अडथळा आणून कर्मचाऱ्यास मारहाण",
        "title_hi": "लोक सेवक को अपने कर्तव्य से रोकने के लिए स्वेच्छा से उपहति",
        "ipc_equivalent": "IPC 332",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 5 years, or fine, or both",
        "description": "Causing hurt to any person being a public servant in discharge of duty.",
        "keywords": [
            "attack on police", "assaulted police officer", "attacked traffic police", "deter public servant",
            "पुलिस पर हमला", "ट्रैफिक पुलिस से मारपीट", "सरकारी काम में बाधा",
            "पोलिसांवर हल्ला", "सरकारी कर्मचाऱ्यास मारहाण", "पोलीस कर्मचाऱ्याची कॉलर पकडली", "सरकारी कामात अडथळा"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "124(1)",
        "sub_section": "1",
        "title": "Voluntarily causing grievous hurt by use of acid, etc.",
        "title_mr": "अ‍ॅसिड हल्ला करून गंभीर दुखापत करणे",
        "title_hi": "तेजाब आदि के प्रयोग से स्वेच्छा से घोर उपहति",
        "ipc_equivalent": "IPC 326A",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment not less than 10 years up to imprisonment for life, and fine",
        "description": "Causes permanent or partial damage or deformity to body by throwing or administering acid.",
        "keywords": [
            "acid attack", "threw acid", "acid thrown on face", "corrosive chemical thrown",
            "तेजाब फेंका", "एसिड हमला", "तेजाब से जलाया",
            "अ‍ॅसिड हल्ला", "अ‍ॅसिड फेकले", "चेहऱ्यावर अ‍ॅसिड टाकले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "126(2)",
        "sub_section": "2",
        "title": "Wrongful restraint",
        "title_mr": "बेकायदेशीर अडवणूक (अडवणे)",
        "title_hi": "सदोष अवरोध",
        "ipc_equivalent": "IPC 341",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Simple imprisonment up to 1 month, or fine up to Rs. 5,000, or both",
        "description": "Voluntarily obstructing any person so as to prevent that person from proceeding in any direction.",
        "keywords": [
            "wrongful restraint", "blocked road", "stopped me forcibly", "prevented from going",
            "रास्ता रोका", "जाने से रोका", "रास्ते में अड़ा दिया",
            "रस्ता अडवला", "जाण्यास मज्जाव केला", "वाटेत अडवून धरले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "127(2)",
        "sub_section": "2",
        "title": "Wrongful confinement",
        "title_mr": "बेकायदेशीर डांबून ठेवणे (अटकवून ठेवणे)",
        "title_hi": "सदोष परिरोध",
        "ipc_equivalent": "IPC 342",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 1 year, or fine up to Rs. 5,000, or both",
        "description": "Wrongfully restraining a person in such a manner as to prevent that person from proceeding beyond circumscribed limits.",
        "keywords": [
            "wrongful confinement", "locked in room", "kept in captivity", "tied up",
            "कमरे में बंद कर दिया", "बंधक बना लिया", "कैद करके रखा",
            "खोलीत डांबून ठेवले", "कोंडून ठेवले", "हातपाय बांधून ठेवले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "132",
        "sub_section": "",
        "title": "Assault or criminal force to deter public servant from discharge of duty",
        "title_mr": "सरकारी कर्तव्यात अडथळा आणण्यासाठी फौजदारी बळाचा वापर",
        "title_hi": "लोक सेवक को कर्तव्य निर्वहन से रोकने के लिए हमला",
        "ipc_equivalent": "IPC 353",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 7 years, or fine, or both",
        "description": "Assaults or uses criminal force to any person being a public servant in execution of duty.",
        "keywords": [
            "assaulted government official", "obstructed police duty", "force against police",
            "सरकारी अधिकारी पर हमला", "ड्यूटी में रुकावट",
            "सरकारी कामात अडथळा आणला", "पोलिसांवर धावून गेले", "शासकीय कामात हस्तक्षेपाचा प्रयत्न"
        ]
    },

    # -------------------------------------------------------------
    # 5. CRIMES AGAINST WOMEN & CHILDREN (BNS 63 - 99)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "64(1)",
        "sub_section": "1",
        "title": "Punishment for Rape",
        "title_mr": "बलात्कार",
        "title_hi": "बलात्कार के लिए दंड",
        "ipc_equivalent": "IPC 376",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Rigorous imprisonment not less than 10 years up to imprisonment for life and fine",
        "description": "Sexual assault committed against a woman without consent.",
        "keywords": [
            "rape", "raped", "sexual assault", "forced sexual intercourse",
            "बलात्कार", "दुष्कर्म", "जबरदस्ती की",
            "बलात्कार केला", "अत्याचार केला", "लैंगिक शोषण केले", "जबरदस्ती केली"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "70(1)",
        "sub_section": "1",
        "title": "Gang Rape",
        "title_mr": "सामूहिक बलात्कार",
        "title_hi": "सामूहिक बलात्कार",
        "ipc_equivalent": "IPC 376D",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Rigorous imprisonment not less than 20 years or life imprisonment (natural life) and fine",
        "description": "Where a woman is raped by one or more persons constituting a group or acting in furtherance of a common intention.",
        "keywords": [
            "gang rape", "multiple men raped", "gangraped",
            "सामूहिक बलात्कार", "गैंगरेप",
            "सामूहिक बलात्कार", "अनेक जणांनी मिळून अत्याचार केला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "74",
        "sub_section": "",
        "title": "Assault or criminal force to woman with intent to outrage her modesty",
        "title_mr": "स्त्रीच्या लज्जेचा भंग करण्याच्या उद्देशाने हल्ला किंवा विनयभंग",
        "title_hi": "महिला की लज्जा भंग करने के आशय से हमला या आपराधिक बल",
        "ipc_equivalent": "IPC 354",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment not less than 1 year up to 5 years and fine",
        "description": "Assaults or uses criminal force to any woman, intending to outrage or knowing it to be likely that he will outrage her modesty.",
        "keywords": [
            "outrage modesty", "molested", "molestation", "touched inappropriately", "groped", "pulled dupatta",
            "छेड़छाड़", "विनयभंग", "लज्जा भंग", "गलत तरीके से छुआ",
            "विनयभंग", "लज्जास्पद वर्तन", "अयोग्य स्पर्श केला", "महिलेला चुकीच्या पद्धतीने स्पर्श केला", "हात पकडला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "75(1)",
        "sub_section": "1",
        "title": "Sexual harassment",
        "title_mr": "लैंगिक छळवणूक",
        "title_hi": "यौन उत्पीड़न",
        "ipc_equivalent": "IPC 354A",
        "cognizable": "Cognizable",
        "bailable": "Bailable (clause i-iii) / Non-Bailable (repeat)",
        "punishment": "Rigorous imprisonment up to 3 years or fine or both",
        "description": "Physical contact involving unwelcome sexually explicit overtures, demanding sexual favours, or showing pornography.",
        "keywords": [
            "sexual harassment", "demanded sexual favours", "sexually coloured remarks",
            "यौन उत्पीड़न", "गंदे इशारे", "अश्लील टिप्पणी",
            "लैंगिक छळ", "अश्लील शेरेबाजी केली", "लैंगिक सुखाची मागणी केली"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "78(1)",
        "sub_section": "1",
        "title": "Stalking",
        "title_mr": "पाठलाग करणे (स्टॉकिंग)",
        "title_hi": "पीछा करना (स्टॉकिंग)",
        "ipc_equivalent": "IPC 354D",
        "cognizable": "Cognizable",
        "bailable": "Bailable (first conviction) / Non-Bailable (repeat)",
        "punishment": "Imprisonment up to 3 years and fine (5 years for repeat)",
        "description": "Follows a woman and contacts or attempts to contact repeatedly despite clear indication of disinterest, or monitors internet use.",
        "keywords": [
            "stalking", "stalked", "following me everywhere", "online stalking", "followed from office",
            "पीछा करना", "पीछे पड़ा हुआ है", "रोज पीछा करता है",
            "पाठलाग केला", "रोज कॉलेजला जाताना पाठलाग करतो", "माझा पाठलाग करत आला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "79",
        "sub_section": "",
        "title": "Word, gesture or act intended to insult modesty of a woman",
        "title_mr": "स्त्रीच्या अब्रूचे नुकसान करणारे शब्द, हावभाव किंवा कृत्य",
        "title_hi": "महिला की मर्यादा का अनादर करने के आशय से शब्द, अंगविक्षेप या कार्य",
        "ipc_equivalent": "IPC 509",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Simple imprisonment up to 3 years and fine",
        "description": "Utters any word, makes any sound or gesture, or exhibits any object intending that it be heard or seen by woman.",
        "keywords": [
            "obscene gesture", "catcalling", "vulgar comments to woman", "insulted woman modesty",
            "गंदी फब्तियां कसी", "अश्लील इशारे किए",
            "अश्लील हावभाव केले", "अश्लील शब्द उच्चारले", "स्त्रीचा अपमान केला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "80",
        "sub_section": "",
        "title": "Dowry death",
        "title_mr": "हुंडाबळी (दहेज हत्या)",
        "title_hi": "दहेज मृत्यु",
        "ipc_equivalent": "IPC 304B",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment not less than 7 years up to life imprisonment",
        "description": "Death of a woman caused by burns or bodily injury occurring within 7 years of marriage with dowry demand harassment.",
        "keywords": [
            "dowry death", "killed for dowry", "burnt for dowry", "dowry harassment death",
            "दहेज हत्या", "दहेज के लिए मार डाला", "दहेज की मांग",
            "हुंडाबळी", "हुंड्यासाठी छळ करून मारले", "हुंड्यापायी जाळले", "हुंड्यासाठी खून"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "85",
        "sub_section": "",
        "title": "Cruelty by husband or relatives of husband",
        "title_mr": "पती किंवा सासरच्या मंडळींकडून छळवणूक",
        "title_hi": "पति या पति के नातेदारों द्वारा क्रूरता",
        "ipc_equivalent": "IPC 498A",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 3 years and fine",
        "description": "Subjecting woman to cruelty by husband or relative of husband for property demand or causing mental/physical harm.",
        "keywords": [
            "domestic violence", "husband harassment", "in-laws harassment", "cruelty by husband", "498a",
            "पति द्वारा प्रताड़ना", "ससुराल वालों का उत्पीड़न", "दहेज प्रताड़ना", "घरेलू हिंसा",
            "सासरच्यांनी छळ केला", "पतीने मारहाण व छळ केला", "हुंड्यासाठी मानसिक व शारीरिक छळ", "घरगुती हिंसाचार"
        ]
    },

    # -------------------------------------------------------------
    # 6. HOMICIDE & ATTEMPT (BNS 100 - 110)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "103(1)",
        "sub_section": "1",
        "title": "Murder",
        "title_mr": "खून (हत्या)",
        "title_hi": "हत्या / कत्ल",
        "ipc_equivalent": "IPC 302",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Death or imprisonment for life and fine",
        "description": "Intentionally causing death of a person without legal justification.",
        "keywords": [
            "murder", "killed", "murdered", "homicide", "slaughtered", "dead body found",
            "हत्या", "कत्ल", "मार डाला", "लाश मिली", "जान से मार दिया",
            "खून", "खून केला", "हत्या केली", "ठार मारले", "मृतदेह आढळला", "जीव घेतला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "106(1)",
        "sub_section": "1",
        "title": "Causing death by negligence",
        "title_mr": "निष्काळजीपणामुळे मृत्यू घडवणे",
        "title_hi": "उपेक्षा द्वारा मृत्यु कारित करना",
        "ipc_equivalent": "IPC 304A",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 5 years and fine",
        "description": "Causing death of any person by doing any rash or negligent act not amounting to culpable homicide.",
        "keywords": [
            "negligent death", "died in accident", "crushed by vehicle", "death by rash driving",
            "लापरवाही से मौत", "दुर्घटना में मौत", "गाड़ी से कुचलकर मौत",
            "अपघातात मृत्यू", "निष्काळजी वाहनाने धडक देऊन मृत्यू", "धडकेत ठार झाले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "109(1)",
        "sub_section": "1",
        "title": "Attempt to murder",
        "title_mr": "खुनाचा प्रयत्न (हत्येचा प्रयत्न)",
        "title_hi": "हत्या का प्रयास",
        "ipc_equivalent": "IPC 307",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 10 years and fine (life imprisonment if hurt is caused)",
        "description": "Doing any act with such intention or knowledge that if death was caused, it would be murder.",
        "keywords": [
            "attempt to murder", "tried to kill", "stabbed in throat", "shot with gun", "attack to kill",
            "जानलेवा हमला", "हत्या की कोशिश", "गोली मारी", "गला दबाया",
            "खुनाचा प्रयत्न", "ठार मारण्याचा प्रयत्न केला", "जीवघेणा हल्ला केला", "गोळी झाडली"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "108",
        "sub_section": "",
        "title": "Abetment of suicide",
        "title_mr": "आत्महत्येस प्रवृत्त करणे",
        "title_hi": "आत्महत्या का दुष्प्रेरण",
        "ipc_equivalent": "IPC 306",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 10 years and fine",
        "description": "If any person commits suicide, whoever abets the commission of such suicide.",
        "keywords": [
            "abetment of suicide", "forced to commit suicide", "suicide note named",
            "आत्महत्या के लिए उकसाया", "सुसाइड नोट",
            "आत्महत्येस प्रवृत्त केले", "आत्महत्या करण्यास भाग पाडले", "सुसाईड नोटमध्ये नाव"
        ]
    },

    # -------------------------------------------------------------
    # 7. KIDNAPPING & TRAFFICKING (BNS 137 - 146)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "137(2)",
        "sub_section": "2",
        "title": "Kidnapping",
        "title_mr": "अपहरण (किडनॅपिंग)",
        "title_hi": "व्यपहरण / अपहरण",
        "ipc_equivalent": "IPC 363",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 7 years and fine",
        "description": "Kidnapping from India or from lawful guardianship of minor under 18 years.",
        "keywords": [
            "kidnap", "kidnapped", "abducted", "missing child", "child taken away",
            "अपहरण", "अगवा", "बच्चे को उठा लिया",
            "अपहरण केले", "किडनॅप केले", "मुलाला पळवून नेले", "अज्ञान मुलीला पळवून नेले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "140(2)",
        "sub_section": "2",
        "title": "Kidnapping or abducting for ransom",
        "title_mr": "खंडणीसाठी अपहरण",
        "title_hi": "फिरौती के लिए अपहरण",
        "ipc_equivalent": "IPC 364A",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Death or imprisonment for life, and fine",
        "description": "Kidnapping or abducting and threatening to cause death or hurt in order to compel payment of ransom.",
        "keywords": [
            "ransom kidnapping", "demanded ransom for child", "crores ransom",
            "फिरौती के लिए अपहरण", "रुपये की मांग की बच्चे के बदले",
            "खंडणीसाठी मुलाचे अपहरण", "पैसे मागण्यासाठी किडनॅप केले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "143(2)",
        "sub_section": "2",
        "title": "Trafficking of person",
        "title_mr": "व्यक्तींची मानवी तस्करी",
        "title_hi": "मानव तस्करी",
        "ipc_equivalent": "IPC 370",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Rigorous imprisonment not less than 7 years up to 10 years and fine",
        "description": "Recruitment, transportation, harbouring, transferring or receipt of person for exploitation.",
        "keywords": [
            "human trafficking", "trafficked girls", "sold for labour", "flesh trade trafficking",
            "मानव तस्करी", "लड़कियों की तस्करी", "बेच दिया",
            "मानवी तस्करी", "मुलींची विक्री केली", "कामगारांची तस्करी"
        ]
    },

    # -------------------------------------------------------------
    # 8. CRIMINAL TRESPASS & HOUSE-BREAKING (BNS 329 - 334)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "329(3)",
        "sub_section": "3",
        "title": "Criminal trespass",
        "title_mr": "गुन्हेगारी स्वरूपाचे अतिक्रमण",
        "title_hi": "आपराधिक अतिचार",
        "ipc_equivalent": "IPC 447",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 3 months, or fine up to Rs. 5,000, or both",
        "description": "Entering into or upon property in possession of another with intent to commit an offence or intimidate/insult.",
        "keywords": [
            "trespassed", "entered property illegally", "encroached land", "trespass",
            "जबरन जमीन में घुसा", "अवैध प्रवेश",
            "अनधिकृत प्रवेश केला", "जागेत जबरदस्तीने शिरले", "अतिक्रमण केले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "331(3)",
        "sub_section": "3",
        "title": "House-breaking by night / Burglary",
        "title_mr": "रात्री घरफोडी करणे (घरफोडी)",
        "title_hi": "रात्रौ गृह-भेदन / सेंधमारी",
        "ipc_equivalent": "IPC 457",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment up to 5 years (up to 14 years if for theft) and fine",
        "description": "Commits lurking house-trespass by night, or house-breaking by night in order to commit offence.",
        "keywords": [
            "house breaking", "burglary", "broke the lock", "entered through window", "night theft lock broke",
            "ताला तोड़कर चोरी", "सेंधमारी", "खिड़की तोड़कर घुसे",
            "घरफोडी", "कुलूप तोडून चोरी", "रात्री कुलूप तोडले", "घराचे कुलूप तोडून मुद्देमाल लांबवला"
        ]
    },

    # -------------------------------------------------------------
    # 9. CRIMINAL INTIMIDATION & MISCHIEF (BNS 324 - 355)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "351(2)",
        "sub_section": "2",
        "title": "Criminal Intimidation",
        "title_mr": "फौजदारी धमकी (धमकावणे)",
        "title_hi": "आपराधिक धमकी",
        "ipc_equivalent": "IPC 506 (Part 1)",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 2 years, or fine, or both",
        "description": "Threatening another with injury to person, reputation or property with intent to cause alarm.",
        "keywords": [
            "threatened", "intimidation", "threatened to ruin", "warning",
            "धमकी", "धमकाया", "डराया धमकाया",
            "धमकी दिली", "धमकावले", "बघून घेण्याची धमकी दिली"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "351(3)",
        "sub_section": "3",
        "title": "Criminal Intimidation with threat to cause death or grievous hurt",
        "title_mr": "जीवे मारण्याची किंवा गंभीर दुखापतीची धमकी देणे",
        "title_hi": "जान से मारने की धमकी देना",
        "ipc_equivalent": "IPC 506 (Part 2)",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 7 years, or fine, or both",
        "description": "If threat be to cause death or grievous hurt, or destruction of property by fire.",
        "keywords": [
            "threat to kill", "death threat", "threatened to shoot", "will kill your family",
            "जान से मारने की धमकी", "गोली मारने की धमकी दी",
            "जीवे मारण्याची धमकी", "ठार मारण्याची धमकी दिली", "जीव घेईन अशी धमकी दिली"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "352",
        "sub_section": "",
        "title": "Intentional insult with intent to provoke breach of peace",
        "title_mr": "शांतता भंग करण्याच्या उद्देशाने अपमान करणे (शिवीगाळ)",
        "title_hi": "शांति भंग करने के इरादे से जानबूझकर अपमान",
        "ipc_equivalent": "IPC 504",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 2 years, or fine, or both",
        "description": "Intentionally insults, and thereby gives provocation to any person intending or knowing it likely to break public peace.",
        "keywords": [
            "abused", "foul language", "provoked fight", "insulted in public", "vulgar abuses",
            "गाली-गलौज", "गालियां दीं", "अपमान किया",
            "शिवीगाळ", "अश्लील शिवीगाळ केली", "शांतता भंग करण्याचा प्रयत्न केला", "अपमानित केले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "324(4)",
        "sub_section": "4",
        "title": "Mischief causing damage to property",
        "title_mr": "मालमत्तेचे नुकसान करणे (नासधूस)",
        "title_hi": "रिष्टि / संपत्ति को नुकसान पहुँचाना",
        "ipc_equivalent": "IPC 427",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 2 years, or fine, or both",
        "description": "Committing mischief and thereby causing loss or damage to the amount of Rs. 20,000 and above.",
        "keywords": [
            "vandalism", "damaged car", "broke glass", "destroyed property", "smashed shop",
            "तोड़फोड़", "गाड़ी में तोड़फोड़ की", "शीशा तोड़ा", "दुकान में नुकसान किया",
            "तोडफोड केली", "वाहनाची तोडफोड", "काचा फोडल्या", "मालमत्तेचे नुकसान केले"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "326(g)",
        "sub_section": "g",
        "title": "Mischief by fire or explosive substance with intent to destroy house",
        "title_mr": "आग लावून घराचे किंवा इमारतीचे नुकसान करणे",
        "title_hi": "गृह आदि को नष्ट करने के आशय से अग्नि द्वारा रिष्टि",
        "ipc_equivalent": "IPC 436",
        "cognizable": "Cognizable",
        "bailable": "Non-Bailable",
        "punishment": "Imprisonment for life, or imprisonment up to 10 years and fine",
        "description": "Commits mischief by fire or any explosive substance intending destruction of any place of worship or dwelling.",
        "keywords": [
            "arson", "set fire to house", "burnt down shop", "petrol bomb",
            "घर में आग लगा दी", "दुकान जला दी", "आगज़नी",
            "घर पेटवून दिले", "दुकानाला आग लावली", "आग लावून नुकसान केले"
        ]
    },

    # -------------------------------------------------------------
    # 10. PUBLIC ORDER, RIOTING & RASH DRIVING (BNS 189 - 281)
    # -------------------------------------------------------------
    {
        "act": "BNS 2023",
        "section": "189(2)",
        "sub_section": "2",
        "title": "Unlawful assembly",
        "title_mr": "बेकायदेशीर मंडळी जमवणे",
        "title_hi": "विधि विरुद्ध जमाव",
        "ipc_equivalent": "IPC 143",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 6 months, or fine, or both",
        "description": "An assembly of five or more persons with common object to overawe government, resist law or commit offence.",
        "keywords": [
            "unlawful assembly", "illegal mob", "gathered 10 people", "crowd blocked",
            "गैरकानूनी जमाव", "भीड़ ने घेराव किया",
            "बेकायदेशीर जमाव जमवला", "जमाव जमवून गोंधळ घातला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "191(2)",
        "sub_section": "2",
        "title": "Rioting",
        "title_mr": "दंगल घडवणे (दंगल)",
        "title_hi": "बलवा / दंगा",
        "ipc_equivalent": "IPC 147",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 2 years, or fine, or both",
        "description": "Whenever force or violence is used by an unlawful assembly, or by any member thereof.",
        "keywords": [
            "rioting", "mob violence", "stone pelting", "clashes",
            "दंगा", "बलवा", "पथराव किया", "हिंसा",
            "दंगल उसळली", "दंगल केली", "दगडफेक केली", "दंगलीत हल्ला केला"
        ]
    },
    {
        "act": "BNS 2023",
        "section": "281",
        "sub_section": "",
        "title": "Rash driving or riding on a public way",
        "title_mr": "सार्वजनिक रस्त्यावर बेदरकारपणे वाहन चालवणे",
        "title_hi": "सार्वजनिक मार्ग पर उतावली या उपेक्षा से वाहन चलाना",
        "ipc_equivalent": "IPC 279",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 6 months, or fine up to Rs. 1,000, or both",
        "description": "Drives any vehicle or rides on any public way in a manner so rash or negligent as to endanger human life.",
        "keywords": [
            "rash driving", "overspeeding", "hit and run", "reckless driver", "driving fast", "accident",
            "तेज रफ्तार से गाड़ी चलाई", "टक्कर मारी", "रैश ड्राइविंग", "सड़क दुर्घटना",
            "बेदरकारपणे गाडी चालवली", "भरधाव वेगाने धडक दिली", "अपघात केला", "धडक देऊन पळाला"
        ]
    },

    # -------------------------------------------------------------
    # 11. THE MAHARASHTRA POLICE ACT (Selected high-frequency sections)
    # -------------------------------------------------------------
    {
        "act": "The Maharashtra Police Act",
        "section": "110",
        "sub_section": "",
        "title": "Behaving indecently in public",
        "title_mr": "सार्वजनिक ठिकाणी असभ्य / अश्लील वर्तन करणे",
        "title_hi": "सार्वजनिक स्थान पर अभद्र व्यवहार",
        "ipc_equivalent": "Section 110 MPA",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Fine or imprisonment",
        "description": "Behaving in an indecent, riotous or disorderly manner in any street or public place.",
        "keywords": [
            "indecent behaviour in public", "drunk on street", "public nuisance brawl", "disorderly in public",
            "सार्वजनिक स्थान पर हुड़दंग", "शराब पीकर सड़क पर तमाशा",
            "सार्वजनिक जागी धिंगाणा", "दारू पिऊन रस्त्यावर गोंधळ", "अश्लील वर्तन केले"
        ]
    },
    {
        "act": "The Maharashtra Police Act",
        "section": "112",
        "sub_section": "",
        "title": "Misbehaviour with intent to provoke a breach of the peace",
        "title_mr": "शांततेचा भंग करण्याच्या हेतूने गैरवर्तन करणे",
        "title_hi": "शांति भंग के आशय से दुर्व्यवहार",
        "ipc_equivalent": "Section 112 MPA",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Fine up to Rs. 100 or imprisonment",
        "description": "Using threatening, abusive or insulting words or behaviour with intent to provoke a breach of the peace.",
        "keywords": [
            "provoke breach of peace", "brawling in public", "instigating crowd",
            "शांति व्यवस्था बिगाड़ना", "सड़क पर झगड़ा शुरू किया",
            "सार्वजनिक शांतता भंग केली", "भांडण उकरून काढले"
        ]
    },
    {
        "act": "The Maharashtra Police Act",
        "section": "115",
        "sub_section": "",
        "title": "Committing nuisance in or near street",
        "title_mr": "रस्त्यावर किंवा सार्वजनिक ठिकाणी उपद्रव करणे",
        "title_hi": "सड़क पर या उसके पास उपद्रव करना",
        "ipc_equivalent": "Section 115 MPA",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Fine up to Rs. 1,200",
        "description": "Committing any nuisance by urinating, defecating or dumping filth in or near any street or public place.",
        "keywords": [
            "nuisance in street", "dumped waste on road", "defiling street",
            "सड़क पर गंदगी फैलाना", "सार्वजनिक उपद्रव",
            "रस्त्यावर कचरा टाकला", "सार्वजनिक ठिकाणी घाण केली"
        ]
    },
    {
        "act": "The Maharashtra Police Act",
        "section": "122",
        "sub_section": "",
        "title": "Being found under suspicious circumstances between sunset and sunrise",
        "title_mr": "सूर्यास्त आणि सूर्योदयाच्या दरम्यान संशयास्पद स्थितीत आढळणे",
        "title_hi": "सूर्यास्त और सूर्योदय के बीच संदिग्ध परिस्थितियों में पाया जाना",
        "ipc_equivalent": "Section 122 MPA",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 1 year and fine",
        "description": "Found between sunset and sunrise having in possession any implement of housebreaking or weapon without valid excuse.",
        "keywords": [
            "suspicious person at night", "roaming at night with tools", "found with cutter at night",
            "रात में संदिग्ध घूमना", "सेंधमारी के औजार के साथ पकड़ा गया",
            "रात्री संशयास्पद फिरताना पकडला", "घरफोडीचे साहित्य घेऊन फिरताना आढळला"
        ]
    },
    {
        "act": "The Maharashtra Police Act",
        "section": "124",
        "sub_section": "",
        "title": "Possession of property of which no satisfactory account can be given",
        "title_mr": "संशयास्पद मालमत्ता बाळगणे (ज्याचा हिशोब देता येत नाही)",
        "title_hi": "ऐसी संपत्ति का कब्जा जिसका कोई संतोषजनक हिसाब न दिया जा सके",
        "ipc_equivalent": "Section 124 MPA",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 1 year, or fine, or both",
        "description": "Whoever has in his possession or conveys in any manner, or offers for sale anything which there is reason to believe is stolen property.",
        "keywords": [
            "unaccounted property", "suspected stolen goods found", "cannot explain jewelry source",
            "संदेहास्पद माल मिला", "चोरी के माल का हिसाब नहीं दे सका",
            "संशयास्पद मुद्देमाल सापडला", "दागिन्यांचा हिशोब देऊ शकला नाही"
        ]
    },
    {
        "act": "The Maharashtra Police Act",
        "section": "130A",
        "sub_section": "",
        "title": "Gambling in street",
        "title_mr": "रस्त्यावर / सार्वजनिक ठिकाणी जुगार खेळणे",
        "title_hi": "सड़क पर जुआ खेलना",
        "ipc_equivalent": "Section 130A MPA",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 6 months and fine",
        "description": "Whoever assembles with others in a street or public place for gaming or betting.",
        "keywords": [
            "street gambling", "betting on street", "cards game for money", "matka gambling",
            "सड़क पर जुआ", "मटका जुआ", "ताश के पत्तों पर बाजी",
            "रस्त्यावर जुगार खेळताना पकडले", "मटका जुगार", "सार्वजनिक ठिकाणी जुगार"
        ]
    },

    # -------------------------------------------------------------
    # 12. THE MOTOR VEHICLES ACT, 1988
    # -------------------------------------------------------------
    {
        "act": "Motor Vehicles Act 1988",
        "section": "181",
        "sub_section": "",
        "title": "Driving vehicles without valid licence",
        "title_mr": "वैध वाहन परवान्याशिवाय वाहन चालवणे",
        "title_hi": "बिना वैध लाइसेंस वाहन चलाना",
        "ipc_equivalent": "Section 181 MV Act",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 3 months, or fine up to Rs. 5,000, or both",
        "description": "Driving a motor vehicle in contravention of section 3 or section 4 without licence or underage.",
        "keywords": [
            "no driving licence", "without license", "driving without dl", "minor driving",
            "बिना लाइसेंस ड्राइविंग", "नाबालिग चला रहा था",
            "लायसन्स नसताना गाडी चालवणे", "विना परवाना वाहन चालवले"
        ]
    },
    {
        "act": "Motor Vehicles Act 1988",
        "section": "184",
        "sub_section": "",
        "title": "Driving dangerously",
        "title_mr": "धोकादायक रीतीने वाहन चालवणे",
        "title_hi": "खतरनाक तरीके से वाहन चलाना",
        "ipc_equivalent": "Section 184 MV Act",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 1 year or fine up to Rs. 5,000 (Rs. 10,000 for repeat)",
        "description": "Drives at speed or in manner dangerous to public having regard to all circumstances, red light jumping, mobile use while driving.",
        "keywords": [
            "dangerous driving", "jumping red light", "phone while driving", "stunt on road", "zig zag driving",
            "खतरनाक ड्राइविंग", "रेड लाइट तोड़ी", "ड्राइविंग करते समय मोबाइल",
            "धोकादायक वाहन चालवले", "सिग्नल तोडला", "मोबाईलवर बोलताना अपघात"
        ]
    },
    {
        "act": "Motor Vehicles Act 1988",
        "section": "185",
        "sub_section": "",
        "title": "Driving by a drunken person or by a person under influence of drugs",
        "title_mr": "मद्यधुंद किंवा अमली पदार्थांच्या नशेत वाहन चालवणे",
        "title_hi": "शराब या नशीले पदार्थों के प्रभाव में वाहन चलाना",
        "ipc_equivalent": "Section 185 MV Act",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 6 months, or fine up to Rs. 10,000 (2 years / Rs. 15,000 repeat)",
        "description": "Driving with alcohol exceeding 30 mg per 100 ml of blood detected by breath analyser.",
        "keywords": [
            "drunk driving", "drink and drive", "breath analyser positive", "alcohol smell driving",
            "शराब पीकर गाड़ी चलाई", "नशे में गाड़ी चलाना", "ड्रिंक एंड ड्राइव",
            "दारू पिऊन गाडी चालवली", "मद्यधुंद अवस्थेत धडक दिली", "नशेत वाहन चालवणे"
        ]
    },
    {
        "act": "Motor Vehicles Act 1988",
        "section": "187",
        "sub_section": "",
        "title": "Punishment for offences relating to accident (Hit and Run / Failure to report)",
        "title_mr": "अपघातानंतर पळून जाणे / माहिती न देणे (हिट अँड रन)",
        "title_hi": "दुर्घटना के बाद भाग जाना / सूचना न देना",
        "ipc_equivalent": "Section 187 MV Act",
        "cognizable": "Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 6 months, or fine up to Rs. 5,000",
        "description": "Failure of driver to stop vehicle, give medical assistance or report accident to police within 24 hours.",
        "keywords": [
            "hit and run", "fled after accident", "did not stop car after hitting", "driver absconded after accident",
            "दुर्घटना के बाद फरार", "टक्कर मारकर भागा", "घायल को छोड़कर भाग गया",
            "अपघातानंतर पसार झाला", "धडक देऊन थांबला नाही", "हिट अँड रन", "वाहन सोडून पळाला"
        ]
    },
    {
        "act": "Motor Vehicles Act 1988",
        "section": "194D",
        "sub_section": "",
        "title": "Penalty for not wearing protective headgear (Helmet)",
        "title_mr": "हेल्मेट न वापरल्याबद्दल दंड",
        "title_hi": "हेलमेट न पहनने पर दंड",
        "ipc_equivalent": "Section 194D MV Act",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Fine of Rs. 1,000 and disqualification of licence for 3 months",
        "description": "Driving or riding motorcycle without wearing protective headgear.",
        "keywords": [
            "no helmet", "without helmet", "helmet violation",
            "बिना हेलमेट", "हेलमेट नहीं पहना था",
            "विना हेल्मेट", "हेल्मेट घातले नव्हते"
        ]
    },
    {
        "act": "Motor Vehicles Act 1988",
        "section": "196",
        "sub_section": "",
        "title": "Driving uninsured vehicle",
        "title_mr": "विमयाशिवाय वाहन चालवणे",
        "title_hi": "बिना बीमा वाहन चलाना",
        "ipc_equivalent": "Section 196 MV Act",
        "cognizable": "Non-Cognizable",
        "bailable": "Bailable",
        "punishment": "Imprisonment up to 3 months, or fine up to Rs. 2,000 (repeat: Rs. 4,000)",
        "description": "Driving or causing vehicle to be driven without valid third-party insurance.",
        "keywords": [
            "uninsured vehicle", "no insurance", "insurance expired",
            "बिना बीमा गाड़ी", "इंश्योरेंस खत्म",
            "विम्याशिवाय गाडी", "विमा उतरवला नव्हता"
        ]
    }
]


def search_statutes(query: str, limit: int = 15):
    """Search statutes by act, section, title, or keywords across languages."""
    q = query.lower().strip()
    if not q:
        return LEGAL_SECTIONS[:limit]

    results = []
    for s in LEGAL_SECTIONS:
        score = 0
        sec_str = str(s['section']).lower()
        act_str = s['act'].lower()
        title_en = s['title'].lower()
        title_mr = s.get('title_mr', '').lower()
        title_hi = s.get('title_hi', '').lower()

        if q == sec_str or q == f"{act_str} {sec_str}":
            score += 20
        elif q in sec_str:
            score += 10
        if q in title_en or q in title_mr or q in title_hi:
            score += 6
        for kw in s['keywords']:
            if q in kw.lower() or kw.lower() in q:
                score += 4
                break

        if score > 0:
            results.append((score, s))

    results.sort(key=lambda x: x[0], reverse=True)
    # At most half from this list, so the 54 acts of law_data.json always show too
    own = [item[1] for item in results[:(limit + 1) // 2]]
    return own + law_search.search(query, limit - len(own))


def _said(keyword: str, text: str) -> bool:
    """The keyword is in the text and not denied ("no property was stolen", "चोरी झाली नाही")."""
    for m in re.finditer(f'(?<![{law_search.LETTER}])' + re.escape(keyword), text):
        # "I do not know who stole it" is still a theft
        denied = (re.search(r"\b(?:no|not|never|didn't|don't)\s+(?!know|see|saw|identif|recogni)(?:\w+\s+){0,4}$",
                            text[:m.start()])
                  or re.match(f'[{law_search.LETTER}]*' + r'\s*(?:झाली|झाला|झाले|केली|हुई|हुआ)?\s*(?:नाही|नहीं)', text[m.end():]))
        if not denied:
            return True
    return False


# "threatened to murder me" is a death threat, not a murder
_DEATH_THREAT = re.compile(r'\bthreat\w*\W+(?:\w+\W+){0,5}?(?:murder|kill|death|shoot)\w*|\b(?:murder|kill|death)\w*\W+threat\w*'
                           r'|(?:मर्डर|हत्या|खून)\S*\s+(?:\S+\s+){0,3}?धमकी')


def match_statutory_sections(text: str, complainant_gender: str = ""):
    """
    Intelligent statutory section matcher analyzing transcribed text.
    Returns matched sections with confidence, trigger keywords, and legal classification.
    """
    lower = _DEATH_THREAT.sub(lambda m: 'death threat' if m[0].isascii() else 'जान से मारने की धमकी', text.lower())
    matched = []
    seen_keys = set()

    for item in LEGAL_SECTIONS:
        key = f"{item['act']}_{item['section']}"
        matched_triggers = []

        for kw in item['keywords']:
            if _said(kw.lower(), lower):
                matched_triggers.append(kw)

        if matched_triggers and key not in seen_keys:
            seen_keys.add(key)
            matched.append({
                "act": item["act"],
                "section": item["section"],
                "sub_section": item.get("sub_section", ""),
                "title": item["title"],
                "title_mr": item.get("title_mr", item["title"]),
                "title_hi": item.get("title_hi", item["title"]),
                "ipc_equivalent": item["ipc_equivalent"],
                "cognizable": item["cognizable"],
                "bailable": item["bailable"],
                "punishment": item["punishment"],
                "description": item["description"],
                "trigger_keywords": matched_triggers[:3],
                "confidence": min(0.96, 0.70 + (0.08 * len(matched_triggers)))
            })

    # Nothing matched: suggest nothing, never a default crime
    matched += law_search.suggest(text)
    return matched
