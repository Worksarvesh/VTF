"""
Legal Glossary and Police Dictionary for Voice-to-FIR System
Consolidates standard legal and criminal justice terminology used in FIRs,
investigations, and Indian court trials.
"""

LEGAL_GLOSSARY = [
    {
        "term": "Accomplice",
        "term_hi": "सह-अपराधी / साथी",
        "term_mr": "सह-आरोपी / साथीदार",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS 45-62 (Abetment & Criminal Conspiracy) / Sec 133 BSA",
        "definition": "A person who has taken part in or aided the commission of a crime.",
        "practical_note": "Can be charged for abetment or common intention under BNS. An accomplice confession can be considered under Section 133 Bharatiya Sakshya Adhiniyam."
    },
    {
        "term": "Accused person",
        "term_hi": "अभियुक्त / आरोपी",
        "term_mr": "संशयित / आरोपी व्यक्ती",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 173 BNSS / FORM-IF1 Item 7",
        "definition": "A person or persons accused of committing a crime but not yet tried for it.",
        "practical_note": "Recorded under Item 7 of FORM-IF1. If unknown, recorded as 'Unknown accused (अज्ञात इसम)'."
    },
    {
        "term": "Acknowledgement",
        "term_hi": "पावती / अभिस्वीकृति",
        "term_mr": "पोहोच पावती / कबुली",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 173(2) BNSS",
        "definition": "A method to certify or declare one's knowledge of some document. It is a statement of acceptance.",
        "practical_note": "Under Sec 173(2) BNSS, a copy of the recorded FIR must be given to the informant/complainant immediately free of cost against formal acknowledgement."
    },
    {
        "term": "Acquaintance Rape",
        "term_hi": "परिचित द्वारा बलात्कार",
        "term_mr": "ओळखीच्या व्यक्तीकडून बलात्कार",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS 64 / BNS 70",
        "definition": "When rape is being committed by a person known or related to the victim.",
        "practical_note": "Requires immediate medical examination under Sec 184 BNSS and statement recording before female magistrate under Sec 183 BNSS."
    },
    {
        "term": "Acquittal",
        "term_hi": "दोषमुक्ति / बरी होना",
        "term_mr": "निर्दोष मुक्तता",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 255 / 265 BNSS",
        "definition": "A conclusion by a judge that the accused person/s are not guilty of the commission of the charged offence/s.",
        "practical_note": "Concludes the trial in favor of the accused when charges are not proven beyond reasonable doubt."
    },
    {
        "term": "Actus Reus",
        "term_hi": "आपराधिक कृत्य",
        "term_mr": "गुन्हेगारी कृत्य (शारीरिक कृती)",
        "category": "Crimes & Penal Offence",
        "statute_ref": "General Principles of Criminal Law",
        "definition": "The unlawful, physical act that constitutes an essential element of a crime, which must usually be combined with mens rea (criminal intent) to prove guilt.",
        "practical_note": "Investigating officer must collect physical/documentary proof of the actual overt act."
    },
    {
        "term": "Adjournment",
        "term_hi": "स्थगन / तारीख आगे बढ़ाना",
        "term_mr": "सुनावणी तहकूब करणे / मुदतवाढ",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 346 BNSS",
        "definition": "The postponement of a case hearing to a later date.",
        "practical_note": "Courts may impose costs for unwarranted adjournments under BNSS."
    },
    {
        "term": "Adjudication",
        "term_hi": "न्यायनिर्णयन",
        "term_mr": "न्यायनिवाडा",
        "category": "Court & Trial Procedure",
        "statute_ref": "Judicial Process",
        "definition": "The legal process of deciding a dispute between two or more parties by a competent authority.",
        "practical_note": "The formal judicial resolution of rights and liabilities."
    },
    {
        "term": "Admissible Evidence",
        "term_hi": "ग्राह्य साक्ष्य / सबूत",
        "term_mr": "न्यायालयात ग्राह्य पुरावा",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "Bharatiya Sakshya Adhiniyam 2023 (BSA)",
        "definition": "The evidence that a trial judge may consider based on statutory provisions. All evidence submitted may not be admissible.",
        "practical_note": "Electronic evidence requires compliance with Section 63 BSA certificate (earlier 65B IEA)."
    },
    {
        "term": "Admission",
        "term_hi": "स्वीकृति / इकरार",
        "term_mr": "कबुली / स्वीकृती",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BSA Sections 15-23",
        "definition": "The acceptance of a document, fact, or statement by a party before the court.",
        "practical_note": "Admissions are substantive evidence against the maker unless explained."
    },
    {
        "term": "Advocate",
        "term_hi": "अधिवक्ता / वकील",
        "term_mr": "वकील / विधीज्ञ",
        "category": "Court & Trial Procedure",
        "statute_ref": "Advocates Act, 1961",
        "definition": "A law graduate entered in any roll under the provisions of the Advocates Act, 1961.",
        "practical_note": "Has the legal right to practice and represent parties before Indian courts."
    },
    {
        "term": "Affidavit",
        "term_hi": "शपथपत्र / हलफनामा",
        "term_mr": "प्रतिज्ञापत्र",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 333 BNSS / CPC Order 19",
        "definition": "A document sworn by a party before a notary asserting that the contents are true to the best of knowledge, information, and belief.",
        "practical_note": "Used to verify facts in bail applications, interim petitions, and court filings."
    },
    {
        "term": "Appeal",
        "term_hi": "अपील / पुनर्विचार याचिका",
        "term_mr": "अपील / वरच्या न्यायालयात दाद",
        "category": "Court & Trial Procedure",
        "statute_ref": "Sections 413-435 BNSS",
        "definition": "A process by which a litigant can approach a higher court/authority challenging the order or judgment of a lower court.",
        "practical_note": "Appeals against convictions lie to Sessions Court or High Court."
    },
    {
        "term": "Appearance",
        "term_hi": "हाजिरी / उपस्थिति",
        "term_mr": "न्यायालयात हजेरी",
        "category": "Court & Trial Procedure",
        "statute_ref": "BNSS Sections 63-93",
        "definition": "A party showing up in court in response to summons or notice, either in person or through their lawyer.",
        "practical_note": "In criminal cases, complainant and accused must appear unless explicitly exempted."
    },
    {
        "term": "Appellant",
        "term_hi": "अपीलकर्ता",
        "term_mr": "अपीलदार",
        "category": "Court & Trial Procedure",
        "statute_ref": "BNSS Chapter XXIX",
        "definition": "A person who files an appeal applying to a higher court for reconsideration of a lower court decision.",
        "practical_note": "Can be the convict appealing against conviction or state appealing against acquittal."
    },
    {
        "term": "Appellate",
        "term_hi": "अपीलीय अधिकार क्षेत्र",
        "term_mr": "अपीलीय अधिकारिता",
        "category": "Court & Trial Procedure",
        "statute_ref": "Constitutional & Criminal Jurisdiction",
        "definition": "Concerned with decisions made by a lower court, tribunal, or authority.",
        "practical_note": "Higher courts exercising supervisory and revisional power over subordinates."
    },
    {
        "term": "Arrears",
        "term_hi": "बकाया मामले",
        "term_mr": "प्रलंबित खटले (विनाकारण उशीर)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Law Commission 245th Report",
        "definition": "Cases showing unwarranted delay in the judicial system beyond standard disposal time.",
        "practical_note": "Monitored under Case Management Information System (CMIS) & e-Courts."
    },
    {
        "term": "Arrest",
        "term_hi": "गिरफ्तारी",
        "term_mr": "अटक",
        "category": "Police Investigation & Custody",
        "statute_ref": "Sections 35-62 BNSS",
        "definition": "The act of taking a person into custody suspected of a crime or offence.",
        "practical_note": "Under Sec 35 BNSS, notice of appearance is default for offences with imprisonment <= 7 years unless arrest criteria are met."
    },
    {
        "term": "Arrest Warrant",
        "term_hi": "गिरफ्तारी वारंट",
        "term_mr": "अटक वॉरंट",
        "category": "Police Investigation & Custody",
        "statute_ref": "Sections 72-83 BNSS",
        "definition": "An order passed by a magistrate or judge authorising law enforcement to arrest a suspected person.",
        "practical_note": "Can be bailable warrant (with bond conditions) or non-bailable warrant (NBW)."
    },
    {
        "term": "Arson",
        "term_hi": "आगजनी / जानबूझकर आग लगाना",
        "term_mr": "आग लावणे / जाळपोळ करणे",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 326 (Mischief by fire or explosive substance)",
        "definition": "A voluntary act of burning property or setting property on fire.",
        "practical_note": "Cognizable, Non-bailable, punishable with up to 10 years or life imprisonment if dwelling house."
    },
    {
        "term": "Assault",
        "term_hi": "हमला / मारपीट की धमकी",
        "term_mr": "हल्ला / मारहाणीची धमकी",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 130 - 136",
        "definition": "A threat or attempt to use criminal force on an individual. Actual physical contact is not required.",
        "practical_note": "Differentiated from Hurt (BNS 115) which involves actual bodily pain or disease."
    },
    {
        "term": "Attachment",
        "term_hi": "कुर्की / जब्ती",
        "term_mr": "जप्ती (मालमत्ता जप्त करणे)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Sections 84-88 BNSS",
        "definition": "An order seizing or attaching property/assets (including bank accounts) to satisfy claims or compel court appearance.",
        "practical_note": "Used under Sec 85 BNSS against proclaimed offenders absconding from trial."
    },
    {
        "term": "Backlog",
        "term_hi": "लंबित मामलों का ढेर",
        "term_mr": "प्रलंबित प्रकरणांची थकबाकी",
        "category": "Court & Trial Procedure",
        "statute_ref": "Law Commission 245th Report",
        "definition": "The accumulation of cases due to institution of new cases exceeding disposal over a given time period.",
        "practical_note": "Systemic metric tracked across Indian High Courts and District Courts."
    },
    {
        "term": "Bail",
        "term_hi": "ज़मानत",
        "term_mr": "जामीन",
        "category": "Sentencing & Bail",
        "statute_ref": "Sections 478-496 BNSS",
        "definition": "Temporary release of an accused person pending trial upon conditions such as personal bond and sureties.",
        "practical_note": "Bailable offences: bail is a statutory right. Non-bailable offences: bail is at court discretion."
    },
    {
        "term": "Beyond Reasonable Doubt",
        "term_hi": "उचित संदेह से परे साबित करना",
        "term_mr": "वाजवी संशयापलीकडे सिद्धता",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "Bharatiya Sakshya Adhiniyam 2023",
        "definition": "The standard of proof required to convict an accused in a criminal case; prosecution must prove every element beyond reasonable doubt.",
        "practical_note": "If any reasonable doubt exists regarding guilt, benefit of doubt goes to the accused."
    },
    {
        "term": "Burden of proof",
        "term_hi": "सबूत का भार",
        "term_mr": "पुराव्याचा भार",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BSA Sections 104-114",
        "definition": "The standard and obligation that parties must satisfy to prove a fact in court.",
        "practical_note": "In criminal cases, burden is on the prosecution. In civil cases, it is based on preponderance of probabilities."
    },
    {
        "term": "Capital punishment",
        "term_hi": "मृत्युदंड / फांसी की सजा",
        "term_mr": "मृत्युदंड / फाशीची शिक्षा",
        "category": "Sentencing & Bail",
        "statute_ref": "BNS Section 4(a) / Sec 405 BNSS",
        "definition": "The death penalty awarded by a Sessions Court for extreme heinous crimes, awarded in rarest of rare cases.",
        "practical_note": "Must be confirmed by the High Court under Section 407 BNSS before execution."
    },
    {
        "term": "Case Number",
        "term_hi": "मुकदमा संख्या",
        "term_mr": "खटला क्रमांक",
        "category": "Court & Trial Procedure",
        "statute_ref": "CIS / e-Courts Rules",
        "definition": "A unique identification number for each court case, composed of case type, serial number, and registration year.",
        "practical_note": "E.g., RCC/142/2026 or Spl. Case/25/2026."
    },
    {
        "term": "Case Status",
        "term_hi": "मामले की स्थिति",
        "term_mr": "खटल्याची सद्यस्थिती",
        "category": "Court & Trial Procedure",
        "statute_ref": "National Judicial Data Grid (NJDG)",
        "definition": "The exact procedural stage at which a case currently stands in court (e.g. appearance, evidence, argument).",
        "practical_note": "Checked live via CNR number on eCourts portal."
    },
    {
        "term": "Cause List",
        "term_hi": "वाद सूची / पेशी सूची",
        "term_mr": "दैनिक सुनावणी यादी",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Registry Rules",
        "definition": "A daily published list of matters scheduled to be heard by each court bench and room number.",
        "practical_note": "Displayed physically outside court halls and online on eCourts."
    },
    {
        "term": "Cause of action",
        "term_hi": "वाद कारण / मुकदमा करने का आधार",
        "term_mr": "दाव्याचे कारण",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 2 Rule 2",
        "definition": "A set of facts and circumstances that gives a party the legal right to initiate action against another.",
        "practical_note": "Must be explicitly detailed in the plaint or complaint."
    },
    {
        "term": "Charge sheet",
        "term_hi": "आरोप पत्र / चालान",
        "term_mr": "दोषारोपपत्र",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 193 BNSS",
        "definition": "A final police report presented to the magistrate detailing the accused, offences, witnesses, and evidence collected.",
        "practical_note": "Must be filed within 60 days (offences <10 yrs) or 90 days (offences >10 yrs/death/life). Default bail granted if delayed under Sec 187(3) BNSS."
    },
    {
        "term": "Circumstantial Evidence",
        "term_hi": "परिस्थितिजन्य साक्ष्य",
        "term_mr": "परिस्थितीजन्य पुरावा",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BSA Principles",
        "definition": "Indirect evidence not based on direct observation that gives rise to a logical inference of a fact.",
        "practical_note": "Requires a complete chain of circumstances leaving no reasonable ground for innocence (Sharad Birdhichand Sarda rule)."
    },
    {
        "term": "Civil Procedure Code",
        "term_hi": "नागरिक प्रक्रिया संहिता",
        "term_mr": "दिवाणी प्रक्रिया संहिता (CPC 1908)",
        "category": "Civil & Writs",
        "statute_ref": "Code of Civil Procedure, 1908",
        "definition": "Codified procedural law governing the administration of civil lawsuits and non-criminal disputes in India.",
        "practical_note": "Governs suits, injunctions, executions, and civil appeals."
    },
    {
        "term": "Civil",
        "term_hi": "दीवानी मामला",
        "term_mr": "दिवाणी",
        "category": "Civil & Writs",
        "statute_ref": "Civil Law",
        "definition": "Non-criminal law encompassing contracts, property, family, torts, and damages.",
        "practical_note": "Remedies usually involve injunctions, specific performance, or monetary compensation."
    },
    {
        "term": "Commissions",
        "term_hi": "कोर्ट कमिश्नर / जांच आयोग",
        "term_mr": "न्यायालयीन आयोग (कमिशन)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 319 BNSS / CPC Order 26",
        "definition": "A person or body appointed by court to examine witnesses, perform local investigation, or inspect accounts.",
        "practical_note": "Useful for spot inspections, boundary disputes, or examining infirm witnesses."
    },
    {
        "term": "Commutation",
        "term_hi": "दंडादेश का लघूकरण",
        "term_mr": "शिक्षा कमी करणे / सौम्य करणे",
        "category": "Sentencing & Bail",
        "statute_ref": "Section 474 BNSS / Art 72 & 161 Constitution",
        "definition": "Substitution of a punishment given to a convict with a less severe form of punishment.",
        "practical_note": "Exercised by the President, Governor, or appropriate government."
    },
    {
        "term": "Complaint",
        "term_hi": "परिवाद / शिकायत",
        "term_mr": "तक्रार / फिर्याद",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 2(1)(h) BNSS",
        "definition": "Any allegation made orally or in writing to a magistrate or police alleging an offence with a view to action.",
        "practical_note": "Private complaints before magistrate are governed by Section 223 BNSS."
    },
    {
        "term": "Conviction",
        "term_hi": "दोषसिद्धि / सजा होना",
        "term_mr": "दोषसिद्धी (गुन्हा शाबीत होणे)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 258 / 268 BNSS",
        "definition": "A final judicial declaration that the accused person is guilty of the charged criminal offences.",
        "practical_note": "Followed by a hearing on the quantum of sentence."
    },
    {
        "term": "Counterclaim",
        "term_hi": "प्रतिदावा",
        "term_mr": "प्रतिदावा",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 8 Rule 6A",
        "definition": "A cross-claim filed by the defendant against the plaintiff in the same civil suit.",
        "practical_note": "Treated as a cross-suit adjudicated jointly with the original plaint."
    },
    {
        "term": "Court Hall",
        "term_hi": "न्यायालय कक्ष",
        "term_mr": "न्यायालय कक्ष",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Infrastructure",
        "definition": "The designated room in a court complex where judicial hearings are conducted.",
        "practical_note": "Designated by room number (e.g. Court Hall No. 5)."
    },
    {
        "term": "Court Notice/Summons",
        "term_hi": "अदालती समन / नोटिस",
        "term_mr": "न्यायालयीन समन्स / नोटीस",
        "category": "Court & Trial Procedure",
        "statute_ref": "Sections 63-71 BNSS",
        "definition": "An official judicial document requiring a person or party to appear on a specified date and time.",
        "practical_note": "Under BNSS, electronic service via SMS/email/messaging app is legally valid."
    },
    {
        "term": "Criminal Procedure Code",
        "term_hi": "दंड प्रक्रिया संहिता (अब BNSS 2023)",
        "term_mr": "फौजदारी प्रक्रिया संहिता (आता BNSS 2023)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Bharatiya Nagarik Suraksha Sanhita, 2023 (BNSS)",
        "definition": "The primary legislation governing the procedure for investigation, arrest, bail, trial, and appeals in criminal law.",
        "practical_note": "Replaced the CrPC 1973 with enhanced digital evidence, forensic timelines, and zero-FIR rights."
    },
    {
        "term": "Criminal",
        "term_hi": "आपराधिक / फौजदारी",
        "term_mr": "फौजदारी / गुन्हेगारी",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS 2023",
        "definition": "Pertaining to offences against society or the state, punishable with imprisonment, detention, or fine.",
        "practical_note": "Prosecuted by the state through Public Prosecutors."
    },
    {
        "term": "Cross-examination",
        "term_hi": "प्रतिपरीक्षा / जिरह",
        "term_mr": "उलटतपासणी",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BSA Sections 140-150",
        "definition": "The examination of a witness by the opposing party to test credibility, accuracy, and point out weaknesses.",
        "practical_note": "Leading questions are permissible during cross-examination."
    },
    {
        "term": "Culpable homicide not amounting to murder",
        "term_hi": "गैर-इरादतन हत्या",
        "term_mr": "सदोष मनुष्यवध (खुनाचा समावेश नसलेला)",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 105 (earlier IPC 304)",
        "definition": "An act causing death with the intention of causing death, or bodily injury likely to cause death, or with knowledge that the act is likely to cause death, falling within exceptions to murder.",
        "practical_note": "Punishable with imprisonment for life or up to 10 years and fine."
    },
    {
        "term": "Date of Hearing",
        "term_hi": "सुनवाई की तारीख",
        "term_mr": "सुनावणीची तारीख (तारीख पेशी)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Procedure",
        "definition": "The scheduled date on which a court takes up a case for proceedings.",
        "practical_note": "Tracked on e-Courts and entered in police station summons register."
    },
    {
        "term": "Date of Institution",
        "term_hi": "दायर करने की तारीख",
        "term_mr": "खटला दाखल झाल्याची तारीख",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Filing System",
        "definition": "The date when a case is formally filed and entered in court registers.",
        "practical_note": "Crucial for calculating statutory limitation periods."
    },
    {
        "term": "Decree Holder",
        "term_hi": "डिक्री धारक",
        "term_mr": "हुकूमनामा धारक",
        "category": "Civil & Writs",
        "statute_ref": "CPC Section 2(3)",
        "definition": "The person in whose favor a judgment and decree has been passed by a court.",
        "practical_note": "Entitled to execute the decree against the judgment debtor."
    },
    {
        "term": "Decree",
        "term_hi": "डिक्री / हुक्मनामा",
        "term_mr": "हुकूमनामा",
        "category": "Civil & Writs",
        "statute_ref": "CPC Section 2(2)",
        "definition": "The formal expression of an adjudication conclusively determining the rights of the parties.",
        "practical_note": "Distinguished from an order; preliminary or final."
    },
    {
        "term": "Defendant",
        "term_hi": "प्रतिवादी",
        "term_mr": "प्रतिवादी",
        "category": "Civil & Writs",
        "statute_ref": "CPC Code",
        "definition": "The party against whom a civil lawsuit is initiated.",
        "practical_note": "Required to file a written statement within statutory time limits."
    },
    {
        "term": "Deferred Sentence",
        "term_hi": "सजा स्थगित करना",
        "term_mr": "शिक्षा पुढे ढकलणे",
        "category": "Sentencing & Bail",
        "statute_ref": "Section 457 BNSS",
        "definition": "Postponement of the execution of a sentence to a future date.",
        "practical_note": "Often granted for pregnant women, appeal filing, or probation evaluation."
    },
    {
        "term": "Delay",
        "term_hi": "विलंब",
        "term_mr": "विलंब (विहित मुदतीपेक्षा उशीर)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Limitation Act / BNSS 513",
        "definition": "A case remaining in the judicial system longer than the standard disposal period.",
        "practical_note": "Condonation of delay requires sufficient cause under Section 5 Limitation Act."
    },
    {
        "term": "Disposal",
        "term_hi": "निपटारा",
        "term_mr": "खटल्याचा निकाल / निपटारा",
        "category": "Court & Trial Procedure",
        "statute_ref": "Case Management",
        "definition": "The final resolution of a case, whether through judgment, dismissal, compromise, or acquittal.",
        "practical_note": "Reflected as case disposal status in police and court records."
    },
    {
        "term": "Dispute",
        "term_hi": "विवाद / झगड़ा",
        "term_mr": "वाद / तंटा",
        "category": "Court & Trial Procedure",
        "statute_ref": "Civil & Criminal Law",
        "definition": "A conflict of claims, rights, or interests giving rise to litigation.",
        "practical_note": "Investigated to discover motive (हेतू) in FIR."
    },
    {
        "term": "District",
        "term_hi": "ज़िला",
        "term_mr": "जिल्हा",
        "category": "Police Investigation & Custody",
        "statute_ref": "FORM-IF1 Item 1",
        "definition": "An administrative territorial unit headed by a District Magistrate / Superintendent of Police / District Judge.",
        "practical_note": "Item 1 of FORM-IF1 captures District name."
    },
    {
        "term": "Evidence",
        "term_hi": "साक्ष्य / सबूत",
        "term_mr": "पुरावा",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "Bharatiya Sakshya Adhiniyam, 2023",
        "definition": "Material, documents, electronic records, statements, or objects presented to court to prove or disprove a fact.",
        "practical_note": "Classified into oral, documentary, and electronic evidence under BSA."
    },
    {
        "term": "Ex Parte",
        "term_hi": "एकतरफ़ा सुनवाई",
        "term_mr": "एकतर्फी सुनावणी / निकाल",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Order 9 Rule 6 / BNSS",
        "definition": "A hearing or judicial decision made in the absence of one party who failed to appear despite notice.",
        "practical_note": "Party can apply to set aside ex-parte order on showing sufficient cause."
    },
    {
        "term": "Examination in chief",
        "term_hi": "मुख्य परीक्षा",
        "term_mr": "सरतपासणी",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BSA Section 142",
        "definition": "The questioning of a witness by the advocate or prosecutor who called that witness.",
        "practical_note": "Witness states their version under oath; leading questions generally disallowed."
    },
    {
        "term": "Exculpatory Evidence",
        "term_hi": "निर्दोषता साबित करने वाला सबूत",
        "term_mr": "आरोपीला निर्दोष ठरवणारा पुरावा",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "Fair Investigation Doctrine",
        "definition": "Evidence that establishes or tends to establish the innocence of the accused person.",
        "practical_note": "Under BNSS, investigating officers must conduct a fair probe and preserve exculpatory material."
    },
    {
        "term": "Executing court",
        "term_hi": "निष्पादन न्यायालय",
        "term_mr": "अंमलबजावणी न्यायालय",
        "category": "Civil & Writs",
        "statute_ref": "CPC Section 38",
        "definition": "The court which executes a decree, usually the court that passed it.",
        "practical_note": "Enforces decrees via attachment, sale, or civil arrest."
    },
    {
        "term": "Execution",
        "term_hi": "निष्पादन / फांसी देना",
        "term_mr": "अंमलबजावणी / फाशी देणे",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Order 21 / BNSS 454",
        "definition": "In civil cases: the enforcement of a decree. In criminal cases: the carrying out of a death sentence.",
        "practical_note": "Converts paper judgments into actual recovery or relief."
    },
    {
        "term": "Executive",
        "term_hi": "कार्यपालिका",
        "term_mr": "कार्यकारी यंत्रणा (प्रशासन)",
        "category": "Rights & Personnel",
        "statute_ref": "Constitutional Law",
        "definition": "The branch of government responsible for enforcing laws and administering governance.",
        "practical_note": "Includes Police, District Magistrate, and administrative machinery."
    },
    {
        "term": "Exhibit",
        "term_hi": "प्रदर्श / पेश साक्ष्य",
        "term_mr": "दाखल केलेला पुरावा (एक्झिबिट)",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BSA / Court Rules",
        "definition": "A document, electronic record, or weapon formally admitted into evidence and marked by the court.",
        "practical_note": "Marked as Exh. P-1 (Prosecution) or Exh. D-1 (Defence)."
    },
    {
        "term": "Fine",
        "term_hi": "जुर्माना",
        "term_mr": "दंड (आर्थिक दंड)",
        "category": "Sentencing & Bail",
        "statute_ref": "BNS Section 4(e) / BNSS 461",
        "definition": "A sum of money imposed by a court on a convicted person as punishment.",
        "practical_note": "Failure to pay fine results in default imprisonment under BNS."
    },
    {
        "term": "FIR",
        "term_hi": "प्रथम सूचना रिपोर्ट (एफआईआर)",
        "term_mr": "प्रथम खबर अहवाल (एफ.आय.आर.)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 173 BNSS (FORM-IF1)",
        "definition": "First Information Report (FIR) is a written document prepared by police when they first receive information regarding a cognizable offence.",
        "practical_note": "Sets criminal law into motion. Under Sec 173(1) BNSS, electronic FIR (e-FIR) is recognized. Free copy must be provided to informant."
    },
    {
        "term": "Forgery",
        "term_hi": "जालसाजी / कूटरचना",
        "term_mr": "खोट्या कागदपत्रांची बनावट / फसवणूक",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 336 - 340 (earlier IPC 463-471)",
        "definition": "The act of making false documents or false electronic records to cause damage or injury to the public or any person.",
        "practical_note": "Cognizable, non-bailable, punishable with up to 2 to 7 years imprisonment."
    },
    {
        "term": "Fundamental Rights",
        "term_hi": "मौलिक अधिकार",
        "term_mr": "मूलभूत हक्क",
        "category": "Rights & Personnel",
        "statute_ref": "Part III of Constitution of India (Articles 12-35)",
        "definition": "Inviolable constitutional rights guaranteed to citizens and persons against state action.",
        "practical_note": "Enforceable via Article 32 (Supreme Court) and Article 226 (High Court)."
    },
    {
        "term": "Garnishee",
        "term_hi": "गार्निशी / देनदार का देनदार",
        "term_mr": "गार्निशी (ऋणकोचा देणेदार)",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 21 Rule 46A",
        "definition": "A third party who owes money to the judgment debtor and is ordered by court to pay it directly to the decree holder.",
        "practical_note": "Commonly used for attaching bank accounts or salaries."
    },
    {
        "term": "Gram Nyayalayas",
        "term_hi": "ग्राम न्यायालय",
        "term_mr": "ग्राम न्यायालय",
        "category": "Court & Trial Procedure",
        "statute_ref": "Gram Nyayalayas Act, 2008",
        "definition": "Village-level courts established to provide speedy and affordable justice to rural citizens.",
        "practical_note": "Headed by Nyayadhikari, having civil and petty criminal jurisdiction."
    },
    {
        "term": "Habeas corpus",
        "term_hi": "बंदी प्रत्यक्षीकरण",
        "term_mr": "हेबियस कॉर्पस (बेकायदेशीर अटकेविरुद्ध रिट)",
        "category": "Civil & Writs",
        "statute_ref": "Article 32 & 226 of Constitution / Sec 482 BNSS",
        "definition": "A high prerogative writ commanding authorities to produce a detained person in court to test the legality of their detention.",
        "practical_note": "Protects against illegal police custody and unlawful detention."
    },
    {
        "term": "Hand Summons/dasti summons",
        "term_hi": "दस्ती समन (हाथों-हाथ समन)",
        "term_mr": "दस्ती समन्स (प्रत्यक्ष हाताने दिलेले समन्स)",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Order 5 Rule 9A",
        "definition": "Delivery of summons directly by hand by the litigant or their advocate to the respondent.",
        "practical_note": "Enables rapid service bypassing postal delays."
    },
    {
        "term": "Hearsay",
        "term_hi": "सुनी-सुनाई बात / अनुश्रुत साक्ष्य",
        "term_mr": "ऐकीव माहिती / पुरावा",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BSA Section 54",
        "definition": "Testimony based on what someone heard others say rather than direct personal knowledge.",
        "practical_note": "Generally inadmissible in court with narrow exceptions (like dying declarations)."
    },
    {
        "term": "Homicide",
        "term_hi": "मानव वध / नरहत्या",
        "term_mr": "मनुष्यवध",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Chapter VI (Offences Affecting Life)",
        "definition": "The act of killing a human being, which may be lawful (justifiable) or unlawful (culpable homicide/murder).",
        "practical_note": "Requires immediate post-mortem examination and inquest report under Sec 194 BNSS."
    },
    {
        "term": "Implied bar",
        "term_hi": "विवक्षित रोक / निहित प्रतिबंध",
        "term_mr": "अप्रत्यक्ष मनाई",
        "category": "Civil & Writs",
        "statute_ref": "CPC Section 9",
        "definition": "A legal claim or right barred by necessary implication of a statute or general principles of law.",
        "practical_note": "Bars civil courts from entertaining matters assigned exclusively to special tribunals."
    },
    {
        "term": "Indigent person",
        "term_hi": "निर्धन व्यक्ति",
        "term_mr": "अकिंचन व्यक्ती (गरीब पक्षकार)",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 33 / Legal Services Authorities Act",
        "definition": "An individual who does not possess the financial means to pay the required court fees.",
        "practical_note": "Entitled to file suits without upfront court fees and receive free legal aid."
    },
    {
        "term": "Inquiry",
        "term_hi": "जांच",
        "term_mr": "चौकशी",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 2(1)(k) BNSS",
        "definition": "Every inquiry, other than a trial, conducted by a Magistrate or Court.",
        "practical_note": "Preliminary inquiry can be conducted before registering an FIR under Sec 173(3) BNSS for specified offences."
    },
    {
        "term": "Indian Penal Code",
        "term_hi": "भारतीय दंड संहिता (अब BNS 2023)",
        "term_mr": "भारतीय दंड संहिता (आता BNS 2023)",
        "category": "Crimes & Penal Offence",
        "statute_ref": "Bharatiya Nyaya Sanhita, 2023 (BNS)",
        "definition": "The primary substantive criminal code defining offences and prescribing punishments in India.",
        "practical_note": "Replaced by BNS 2023 on 1st July 2024. All FIRs for new offences must cite BNS sections."
    },
    {
        "term": "Interpretation",
        "term_hi": "निर्वचन / व्याख्या",
        "term_mr": "कायद्याचा अन्वयार्थ",
        "category": "Court & Trial Procedure",
        "statute_ref": "Statutory Interpretation",
        "definition": "The process of determining the intended legal meaning of a statute, constitution, or document.",
        "practical_note": "Judicial construction applying literal, golden, or purposive interpretation rules."
    },
    {
        "term": "Interlocutory Application",
        "term_hi": "अंतरिम आवेदन",
        "term_mr": "मध्यंतर अर्ज (अंतरिम अर्ज)",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC / BNSS Interim Applications",
        "definition": "An application filed during the pendency of a case seeking temporary or interim relief before final judgment.",
        "practical_note": "E.g., temporary injunction, interim maintenance, or preservation of property."
    },
    {
        "term": "Interrogation",
        "term_hi": "पूछताछ",
        "term_mr": "चौकशी / विचारपूस",
        "category": "Police Investigation & Custody",
        "statute_ref": "Sections 175-180 BNSS",
        "definition": "The formal questioning of a suspect, accused, or witness by law enforcement agencies during an investigation.",
        "practical_note": "Third-degree or torture is strictly illegal under D.K. Basu guidelines and BNS. Audio-video recording permitted under BNSS."
    },
    {
        "term": "Investigation",
        "term_hi": "अन्वेषण / तफ़्तीश",
        "term_mr": "तपास (गुन्ह्याचा तपास)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 2(1)(l) BNSS",
        "definition": "Includes all proceedings conducted by police for collection of evidence regarding commission of an offence.",
        "practical_note": "Includes spot inspection, panchnama, seizure of property, forensic analysis, and witness examination."
    },
    {
        "term": "Issues",
        "term_hi": "विवादक / विचारणीय प्रश्न",
        "term_mr": "वादमुद्दे",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Order 14",
        "definition": "Material points of fact or law affirmed by one party and denied by the other, framed by court for trial.",
        "practical_note": "Determines the precise questions on which evidence must be led."
    },
    {
        "term": "Judge",
        "term_hi": "न्यायाधीश / जज",
        "term_mr": "न्यायाधीश",
        "category": "Rights & Personnel",
        "statute_ref": "BNS Section 2(16) / BNSS",
        "definition": "A public officer officially empowered to preside over court proceedings and decide cases in a court of law.",
        "practical_note": "Judicial officers are protected under Judicial Officers Protection Act."
    },
    {
        "term": "Judgment debtor",
        "term_hi": "निर्णित ऋणी",
        "term_mr": "हुकूमनामा देणेदार",
        "category": "Civil & Writs",
        "statute_ref": "CPC Section 2(10)",
        "definition": "The person against whom a court has passed a decree or order.",
        "practical_note": "Liable to satisfy the judgment through payment, surrender of property, or execution."
    },
    {
        "term": "Judgment",
        "term_hi": "फैसला / निर्णय",
        "term_mr": "न्यायनिर्णय",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 392 BNSS / CPC Section 2(9)",
        "definition": "The formal statement given by the judge of the grounds of a decree or final order determining rights.",
        "practical_note": "Must contain points for determination, decision, and reasons for the decision."
    },
    {
        "term": "Judicial Custody",
        "term_hi": "न्यायिक हिरासत (जेल)",
        "term_mr": "न्यायालयीन कोठडी (मॅजिस्ट्रेट कोठडी)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 187 BNSS",
        "definition": "Detention of an accused person in prison/jail under the control of the concerned Magistrate.",
        "practical_note": "Accused is lodged in central/district jail, not in police station lockup. Interrogation requires court permission."
    },
    {
        "term": "Judiciary",
        "term_hi": "न्यायपालिका",
        "term_mr": "न्यायव्यवस्था",
        "category": "Rights & Personnel",
        "statute_ref": "Constitution of India Part V & VI",
        "definition": "The system of courts that interprets and applies the law in the name of the state.",
        "practical_note": "Independent branch comprising Supreme Court, High Courts, and Subordinate Courts."
    },
    {
        "term": "Jurisdiction",
        "term_hi": "अधिकार क्षेत्र / क्षेत्राधिकार",
        "term_mr": "अधिकारक्षेत्र (हद्द)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Sections 197-209 BNSS / Police Station Jurisdiction",
        "definition": "The legal power and authority of a court or police station to inquire into, investigate, and decide a case.",
        "practical_note": "If incident occurs outside PS boundary, Zero-FIR must still be registered under Sec 173(1) BNSS and transferred."
    },
    {
        "term": "Juvenile",
        "term_hi": "किशोर / बाल अपचारी",
        "term_mr": "बाल गुन्हेगार (विधि संघर्षग्रस्त बालक)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Juvenile Justice (Care and Protection of Children) Act, 2015",
        "definition": "A person under the age of 18 years accused of committing an offence.",
        "practical_note": "Must NOT be placed in police lockup or handcuffs. Produced before Juvenile Justice Board (JJB) within 24 hours."
    },
    {
        "term": "Lawyer",
        "term_hi": "वकील",
        "term_mr": "वकील",
        "category": "Rights & Personnel",
        "statute_ref": "Advocates Act",
        "definition": "A professional qualified to advise on law and represent clients in legal matters.",
        "practical_note": "Accused has a constitutional right to consult a legal practitioner of choice (Art 22(1))."
    },
    {
        "term": "Legal representative",
        "term_hi": "कानूनी प्रतिनिधि / वारिस",
        "term_mr": "कायदेशीर प्रतिनिधी (वारसदार)",
        "category": "Civil & Writs",
        "statute_ref": "CPC Section 2(11)",
        "definition": "A person who in law represents the estate of a deceased person.",
        "practical_note": "Substituted in pending litigation upon death of a party."
    },
    {
        "term": "Legislative Assembly",
        "term_hi": "विधानसभा",
        "term_mr": "विधानसभा",
        "category": "Rights & Personnel",
        "statute_ref": "Constitution of India Art 168",
        "definition": "The elected lower house of state legislature responsible for enacting state laws.",
        "practical_note": "Enacts state-specific police amendments (e.g. Maharashtra Police Act)."
    },
    {
        "term": "Legislature",
        "term_hi": "विधायिका / संसद",
        "term_mr": "कायदेमंडळ (संसद / विधिमंडळ)",
        "category": "Rights & Personnel",
        "statute_ref": "Constitutional Law",
        "definition": "The organ of government empowered to make, amend, or repeal laws.",
        "practical_note": "Parliament enacts central statutes like BNS, BNSS, and BSA."
    },
    {
        "term": "Limitation",
        "term_hi": "परिसीमा काल",
        "term_mr": "मुदत (मर्यादा कायदा)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 513-519 BNSS / Limitation Act 1963",
        "definition": "The maximum statutory time limit within which legal proceedings must be initiated.",
        "practical_note": "No limitation applies to criminal offences punishable with more than 3 years imprisonment."
    },
    {
        "term": "Litigant",
        "term_hi": "मुकदमेबाज / पक्षकार",
        "term_mr": "दावेदार / पक्षकार",
        "category": "Court & Trial Procedure",
        "statute_ref": "Civil & Criminal Procedure",
        "definition": "A person or party involved in a lawsuit.",
        "practical_note": "Can be complainant, appellant, petitioner, plaintiff, or defendant."
    },
    {
        "term": "Lok Adalats",
        "term_hi": "लोक अदालत",
        "term_mr": "लोक अदालत",
        "category": "Court & Trial Procedure",
        "statute_ref": "Legal Services Authorities Act, 1987",
        "definition": "Alternative dispute resolution forum where disputes pending in court or pre-litigation are settled amicably.",
        "practical_note": "Lok Adalat awards are final, binding, deemed civil court decrees with no appeal."
    },
    {
        "term": "Malice",
        "term_hi": "द्वेष / दुर्भाव",
        "term_mr": "आकस / दुष्ट हेतू",
        "category": "Crimes & Penal Offence",
        "statute_ref": "Criminal Jurisprudence",
        "definition": "The intentional doing of a wrongful act without just cause or excuse.",
        "practical_note": "Investigated to establish criminal mens rea in malicious prosecution and bodily harm."
    },
    {
        "term": "Mandatory minimum sentence",
        "term_hi": "अनिवार्य न्यूनतम सजा",
        "term_mr": "किमान अनिवार्य शिक्षा",
        "category": "Sentencing & Bail",
        "statute_ref": "BNS Section 64, 70 / NDPS Act / POCSO",
        "definition": "A statutory minimum sentence prescribed by law which a judge cannot reduce regardless of circumstances.",
        "practical_note": "E.g., life imprisonment for gang rape of a minor under BNS."
    },
    {
        "term": "Mediation",
        "term_hi": "मध्यस्थता / सुलह",
        "term_mr": "मध्यस्थी",
        "category": "Court & Trial Procedure",
        "statute_ref": "Mediation Act, 2023 / CPC Section 89",
        "definition": "A structured dispute resolution process where a neutral third party helps parties reach voluntary agreement.",
        "practical_note": "Commonly referred in matrimonial, commercial, and compoundable criminal disputes."
    },
    {
        "term": "Mens Rea",
        "term_hi": "आपराधिक मंशा / दुराशय",
        "term_mr": "गुन्हेगारी हेतू (मनाचा दुष्ट विचार)",
        "category": "Crimes & Penal Offence",
        "statute_ref": "General Principles of Criminal Liability",
        "definition": "Criminal intent or a guilty mind; the mental element required to constitute crime alongside actus reus.",
        "practical_note": "Exceptions include strict liability offences (e.g. rash driving, pollution offences)."
    },
    {
        "term": "Merits",
        "term_hi": "गुण-दोष के आधार पर",
        "term_mr": "गुणवत्तेवर (खटल्याच्या वस्तुस्थितीवर)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Judicial Procedure",
        "definition": "The substantive rights, facts, and legal grounds of a case rather than mere procedural technicalities.",
        "practical_note": "Dismissal on merits precludes filing of a fresh suit on same cause of action."
    },
    {
        "term": "Mitigating Circumstances",
        "term_hi": "सजा कम करने वाली परिस्थितियां",
        "term_mr": "दोष कमी करणारी परिस्थिती",
        "category": "Sentencing & Bail",
        "statute_ref": "BNS Sentencing Guidelines",
        "definition": "Facts that lessen the severity of a crime or the offender's culpability (e.g. young age, first offence, remorse).",
        "practical_note": "Argued by defense advocates during hearing on quantum of sentence."
    },
    {
        "term": "Modus Operandi",
        "term_hi": "अपराध करने का तरीका",
        "term_mr": "गुन्हा करण्याची पद्धत",
        "category": "Police Investigation & Custody",
        "statute_ref": "CCTNS Crime Mapping / Police Manual",
        "definition": "The distinct method or operating pattern employed by a criminal to commit a crime.",
        "practical_note": "Recorded in CCTNS & Crime Register to track habitual offenders and gang signatures."
    },
    {
        "term": "Murder",
        "term_hi": "हत्या / कत्ल",
        "term_mr": "खून (हत्या)",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 101 & 103 (earlier IPC 300 & 302)",
        "definition": "An act committed with intention to cause death, or causing bodily injury known to be sufficient in ordinary course of nature to cause death.",
        "practical_note": "Punishable with death or imprisonment for life and fine under BNS Section 103."
    },
    {
        "term": "Notice",
        "term_hi": "सूचना / नोटिस",
        "term_mr": "सूचना / नोटीस",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 35(3) BNSS",
        "definition": "Official communication notifying a party of legal proceedings, obligations, or requirement to appear.",
        "practical_note": "Notice under Sec 35(3) BNSS requires a person to appear before police without arrest."
    },
    {
        "term": "Objection",
        "term_hi": "आपत्ति / ऐतराज",
        "term_mr": "हरकत / आक्षेप",
        "category": "Court & Trial Procedure",
        "statute_ref": "Trial Practice",
        "definition": "A formal protest raised in court against a witness question, piece of evidence, or procedural irregularity.",
        "practical_note": "Overruled or sustained by the presiding judge."
    },
    {
        "term": "Order",
        "term_hi": "आदेश",
        "term_mr": "आदेश",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Section 2(14) / BNSS",
        "definition": "A formal direction issued by a court or magistrate directing a party to do or refrain from doing an act.",
        "practical_note": "Interlocutory or final; non-compliance attracts contempt of court."
    },
    {
        "term": "Original Jurisdiction",
        "term_hi": "प्रारंभिक अधिकारिता",
        "term_mr": "मूळ अधिकारिता",
        "category": "Court & Trial Procedure",
        "statute_ref": "Constitution Art 32 & 131 / BNSS",
        "definition": "The authority of a court to hear and decide a case at the first instance rather than by way of appeal.",
        "practical_note": "Magistrate and Sessions Courts exercise original criminal jurisdiction."
    },
    {
        "term": "Pecuniary jurisdiction",
        "term_hi": "धन संबंधी क्षेत्राधिकार",
        "term_mr": "आर्थिक अधिकारिता",
        "category": "Civil & Writs",
        "statute_ref": "Civil Courts Act / CPC Section 6",
        "definition": "The maximum monetary value of suits that a particular civil court is authorized to adjudicate.",
        "practical_note": "Determines whether a suit is filed before Civil Judge Junior Division or Senior Division."
    },
    {
        "term": "Pendency",
        "term_hi": "लंबन / अनिर्णीत मामले",
        "term_mr": "प्रलंबितता",
        "category": "Court & Trial Procedure",
        "statute_ref": "NJDG Metrics",
        "definition": "All cases instituted in court that have not yet been disposed of, regardless of when filed.",
        "practical_note": "Tracked systematically on national dashboards to allocate judicial resources."
    },
    {
        "term": "Personal Bond",
        "term_hi": "निजी मुचलका / ज़मानतनामा",
        "term_mr": "वैयक्तिक हमीपत्र (पर्सनल बाँड)",
        "category": "Sentencing & Bail",
        "statute_ref": "Section 480 BNSS",
        "definition": "A written undertaking executed by the accused promising to appear for hearings upon release without monetary deposit upfront.",
        "practical_note": "Executed before the Station House Officer (SHO) or Court for release."
    },
    {
        "term": "Petition",
        "term_hi": "याचिका / अर्ज़ी",
        "term_mr": "याचिका / अर्ज",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Practice",
        "definition": "A formal written request presented to a court of law praying for specific relief or remedy.",
        "practical_note": "Used for bail petitions, writ petitions, and revision petitions."
    },
    {
        "term": "Petitioner",
        "term_hi": "याचिकाकर्ता",
        "term_mr": "याचिकाकर्ता",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Practice",
        "definition": "The party who presents a formal petition to a court of law.",
        "practical_note": "Corresponds to the plaintiff or appellant."
    },
    {
        "term": "Plaint",
        "term_hi": "वादपत्र",
        "term_mr": "दावा अर्ज (वादपत्र)",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 7",
        "definition": "A legal pleading filed by the plaintiff containing cause of action, facts, and relief claimed.",
        "practical_note": "Commences a civil lawsuit in court."
    },
    {
        "term": "Plaintiff",
        "term_hi": "वादी",
        "term_mr": "वादी (दावा दाखल करणारा)",
        "category": "Civil & Writs",
        "statute_ref": "CPC",
        "definition": "The party who files a civil lawsuit seeking judicial relief.",
        "practical_note": "Bears the burden of proving civil allegations on balance of probabilities."
    },
    {
        "term": "Plea bargain",
        "term_hi": "दोष स्वीकार समझौता",
        "term_mr": "गुन्हा कबुली करार (प्ली बार्गेनिंग)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Sections 289-300 BNSS",
        "definition": "A pre-trial negotiation where the accused agrees to plead guilty to a lesser charge in exchange for reduced punishment.",
        "practical_note": "Available for offences with punishment under 7 years, not affecting socio-economic condition or women/children."
    },
    {
        "term": "Plea",
        "term_hi": "दोष स्वीकरण या इनकार",
        "term_mr": "गुन्हा कबूल / अमान्य असल्याचे निवेदन",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 251 / 263 BNSS",
        "definition": "The formal answer given by the accused to the charges framed (Guilty or Not Guilty).",
        "practical_note": "If accused pleads guilty, court may convict; otherwise trial commences."
    },
    {
        "term": "Pleadings",
        "term_hi": "अभिवचन",
        "term_mr": "अभिवचने (दावा व कैफियत)",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Order 6",
        "definition": "Written statements filed by litigants stating their respective factual claims and legal defenses.",
        "practical_note": "Evidence cannot be led outside the scope of pleaded facts."
    },
    {
        "term": "Police Custody",
        "term_hi": "पुलिस रिमांड / पुलिस हिरासत",
        "term_mr": "पोलीस कोठडी (पीसीआर)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 187 BNSS",
        "definition": "Physical custody of the accused person detained in the lockup of a police station for interrogation.",
        "practical_note": "Granted by Magistrate for a maximum of 15 days in whole or in parts during the initial 40/60 day investigation period under Sec 187(2) BNSS."
    },
    {
        "term": "Prayer",
        "term_hi": "प्रार्थना / अनुतोष",
        "term_mr": "मागणी / प्रार्थना (दाव्यातील मागणी)",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Order 7 Rule 7",
        "definition": "The concluding section of a plaint or petition setting out the specific relief demanded from court.",
        "practical_note": "Courts generally do not grant relief not specifically prayed for."
    },
    {
        "term": "Precedent",
        "term_hi": "पूर्वनिर्णय / न्यायिक नज़ीर",
        "term_mr": "पूर्वनिर्णय (न्यायालयीन दाखला)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Article 141 of Constitution",
        "definition": "A legal principle established in an earlier case that binds lower courts when deciding similar questions.",
        "practical_note": "Law declared by Supreme Court is binding on all courts in India."
    },
    {
        "term": "Pre-emption",
        "term_hi": "हक-ए-शुफ़ा / अग्रक्रय अधिकार",
        "term_mr": "अग्रक्रयाधिकार (प्रथम खरेदीचा हक्क)",
        "category": "Civil & Writs",
        "statute_ref": "Property Law",
        "definition": "The preferential right to purchase immovable property before another buyer.",
        "practical_note": "Recognized under custom, co-ownership, or specific tenancy statutes."
    },
    {
        "term": "Prima facie",
        "term_hi": "प्रथम दृष्टया",
        "term_mr": "प्रथमदर्शनी",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "BNSS Discharge Provisions (Sec 250)",
        "definition": "At first sight; sufficient evidence to raise a presumption of fact unless rebutted.",
        "practical_note": "If a prima facie case is made out from charge sheet and panchnama, charges are framed."
    },
    {
        "term": "Probation",
        "term_hi": "परिवीक्षा / अच्छे आचरण की शर्त पर रिहाई",
        "term_mr": "परिवीक्षा (चांगल्या वर्तणुकीवर सुटका)",
        "category": "Sentencing & Bail",
        "statute_ref": "Section 401 BNSS / Probation of Offenders Act 1958",
        "definition": "Release of a convicted offender from prison subject to good behavior and supervision under probation officer.",
        "practical_note": "Encourages rehabilitation of young or first-time offenders."
    },
    {
        "term": "Procedural",
        "term_hi": "प्रक्रियात्मक कानून",
        "term_mr": "प्रक्रियात्मक कायदा",
        "category": "Court & Trial Procedure",
        "statute_ref": "BNSS / CPC / BSA",
        "definition": "Law prescribing the steps, methods, and machinery to enforce legal rights and substantive statutes.",
        "practical_note": "Governs how arrests, searches, trials, and executions are carried out."
    },
    {
        "term": "Proceedings",
        "term_hi": "कार्यवाही",
        "term_mr": "न्यायालयीन कामकाज / कारवाई",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Practice",
        "definition": "The formal business conducted by a judicial officer or court of law during hearing of a case.",
        "practical_note": "Recorded sequentially in the court order sheet (रोजकामे)."
    },
    {
        "term": "Public Prosecutor",
        "term_hi": "सरकारी वकील / लोक अभियोजक",
        "term_mr": "सरकारी वकील (पब्लिक प्रॉसिक्युटर)",
        "category": "Rights & Personnel",
        "statute_ref": "Sections 18-20 BNSS",
        "definition": "An advocate appointed by state government to conduct criminal prosecutions on behalf of the state.",
        "practical_note": "Represents the societal interest in punishing offenders and aiding fair justice."
    },
    {
        "term": "Rape",
        "term_hi": "बलात्कार / शीलभंग",
        "term_mr": "बलात्कार",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 63 - 72 (earlier IPC 375-376)",
        "definition": "Sexual intercourse with a woman against her will, without consent, under fraud/coercion, or under age of 18 years.",
        "practical_note": "Cognizable, non-bailable, minimum 10 years to life imprisonment. FIR must be recorded by a woman officer under Sec 173(1) proviso BNSS."
    },
    {
        "term": "Record",
        "term_hi": "अभिलेख / कोर्ट रिकॉर्ड",
        "term_mr": "न्यायालयीन अभिलेख",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 403 BNSS",
        "definition": "The complete chronological archive of pleadings, evidence, exhibits, and orders maintained for a case.",
        "practical_note": "Summoned by appellate or revisional courts to test legality of orders."
    },
    {
        "term": "Recusal",
        "term_hi": "पीछे हटना / खुद को अलग करना",
        "term_mr": "खटल्यातून स्वतःला वेगळे करणे",
        "category": "Court & Trial Procedure",
        "statute_ref": "Natural Justice Principles",
        "definition": "Voluntary withdrawal of a judge from presiding over a case due to potential bias, personal interest, or conflict.",
        "practical_note": "Upholds the maxim 'justice must not only be done, but seen to be done'."
    },
    {
        "term": "Registry",
        "term_hi": "रजिस्ट्री / पंजीयन कार्यालय",
        "term_mr": "नोंदणी शाखा (रजिस्ट्री)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Administration",
        "definition": "The administrative office of the court that scrutinizes, registers, and maintains files and pleadings.",
        "practical_note": "Allocates CNR number and scrutinizes defects in filings."
    },
    {
        "term": "Rejoinder",
        "term_hi": "प्रत्युत्तर",
        "term_mr": "प्रत्युत्तर अर्ज",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Order 8 Rule 9",
        "definition": "A responsive pleading filed by the plaintiff rebutting new facts raised in defendant's written statement.",
        "practical_note": "Filed only with prior leave of the court."
    },
    {
        "term": "Remand",
        "term_hi": "रिमांड / हिरासत में भेजना",
        "term_mr": "रिमांड (कोठडी वाढवून देणे / पुनर्चौकशी)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Section 187 BNSS",
        "definition": "Sending an accused back to police or judicial custody by a magistrate when investigation is incomplete within 24 hours of arrest. Also, sending a case back from higher court to lower court for retrial.",
        "practical_note": "Police must produce accused before magistrate within 24 hours excluding travel time."
    },
    {
        "term": "Representative suit",
        "term_hi": "प्रतिनिधिक वाद",
        "term_mr": "प्रातिनिधिक दावा",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 1 Rule 8",
        "definition": "A lawsuit filed by one or more persons on behalf of numerous persons having the same interest in the dispute.",
        "practical_note": "Requires public notice to all affected parties by court order."
    },
    {
        "term": "Respondent",
        "term_hi": "प्रत्यर्थी / उत्तरदाता",
        "term_mr": "प्रतिवादी / उत्तर देणारा",
        "category": "Court & Trial Procedure",
        "statute_ref": "Appellate Procedure",
        "definition": "The party against whom an appeal, writ petition, or revision is filed in a higher court.",
        "practical_note": "Replies to the grounds of appeal filed by the appellant."
    },
    {
        "term": "Review",
        "term_hi": "पुनर्विलोकन",
        "term_mr": "पुनर्विलोकन (पुनरावलोकन)",
        "category": "Court & Trial Procedure",
        "statute_ref": "CPC Section 114 & Order 47 / Constitution Art 137",
        "definition": "Re-examination of a judgment by the same court to rectify a patent error apparent on the face of the record.",
        "practical_note": "Cannot be used as an appeal in disguise."
    },
    {
        "term": "Right",
        "term_hi": "अधिकार / हक़",
        "term_mr": "अधिकार / हक्क",
        "category": "Rights & Personnel",
        "statute_ref": "Jurisprudence & Constitutional Law",
        "definition": "A legally recognized and protected interest backed by the force of the state.",
        "practical_note": "Ubi jus ibi remedium: where there is a right, there is a remedy."
    },
    {
        "term": "Robbery",
        "term_hi": "डकैती / लूट",
        "term_mr": "दरोडा / जबरी चोरी (लूट)",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 309 - 313 (earlier IPC 390-392)",
        "definition": "Theft is robbery when the offender causes or attempts to cause death, hurt, or wrongful restraint, or fear of instant death/hurt.",
        "practical_note": "Cognizable, non-bailable, punishable with rigorous imprisonment up to 10 or 14 years on highway."
    },
    {
        "term": "Search Warrant",
        "term_hi": "तलाशी वारंट",
        "term_mr": "झडती वॉरंट (सर्च वॉरंट)",
        "category": "Police Investigation & Custody",
        "statute_ref": "Sections 96-104 BNSS",
        "definition": "A judicial order issued by a magistrate directing police to enter and search specified premises for property, documents, or detained persons.",
        "practical_note": "Requires presence of independent panchas (witnesses) and drawing of search panchnama."
    },
    {
        "term": "Separation of Powers",
        "term_hi": "शक्तियों का पृथक्करण",
        "term_mr": "अधिकार विभाजन (सत्तेचे विकेंद्रीकरण)",
        "category": "Rights & Personnel",
        "statute_ref": "Article 50 of Constitution",
        "definition": "Constitutional division of state authority among distinct branches: Legislature, Executive, and Judiciary.",
        "practical_note": "Article 50 directs the state to separate the judiciary from the executive in public services."
    },
    {
        "term": "Set off",
        "term_hi": "मुजरा / परस्पर समाधान",
        "term_mr": "वजावट (रक्कम वजा करणे)",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 8 Rule 6 / BNSS Sec 467",
        "definition": "In civil law: adjustment of debts claimed by defendant against plaintiff's claim. In criminal law: period of detention undergone set off against sentence of imprisonment.",
        "practical_note": "Section 467 BNSS mandates setting off undertrial custody period against final imprisonment."
    },
    {
        "term": "Settlement",
        "term_hi": "समझौता / राजीनामा",
        "term_mr": "तडजोड / समेट",
        "category": "Court & Trial Procedure",
        "statute_ref": "Section 359 BNSS (Compounding) / CPC Sec 89",
        "definition": "An amicable agreement reached between conflicting parties terminating dispute without further trial.",
        "practical_note": "Compoundable offences can be settled with victim consent with or without court permission."
    },
    {
        "term": "Special Courts",
        "term_hi": "विशेष अदालत",
        "term_mr": "विशेष न्यायालय",
        "category": "Court & Trial Procedure",
        "statute_ref": "POCSO, NDPS, SC/ST Prevention of Atrocities Acts",
        "definition": "Designated courts established by statute to try specific categories of sensitive offences expeditiously.",
        "practical_note": "Presided over by Sessions Judges with special fast-track trial powers."
    },
    {
        "term": "Stage of the Case",
        "term_hi": "मुकदमे का चरण",
        "term_mr": "खटल्याचा टप्पा",
        "category": "Court & Trial Procedure",
        "statute_ref": "Criminal Trial Steps",
        "definition": "The sequential milestones in court proceedings: Filing, Summons, Appearance, Charge framing, Evidence, Arguments, Judgment.",
        "practical_note": "Recorded at each court hearing in the daily board."
    },
    {
        "term": "Statute",
        "term_hi": "संविधि / कानून",
        "term_mr": "कायदा / संविधी",
        "category": "Rights & Personnel",
        "statute_ref": "Statutory Law",
        "definition": "An official act or law formally enacted by parliament or state legislative assembly.",
        "practical_note": "Provides the legal authority under which police register offences and investigate."
    },
    {
        "term": "Substantive",
        "term_hi": "मूल विधि / सारवान कानून",
        "term_mr": "मूलभूत कायदा (हक्क व गुन्हे व्याख्या)",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS 2023 / Contract Act",
        "definition": "Statutory law that creates, defines, and regulates rights, duties, offences, and liabilities of parties.",
        "practical_note": "Contrasted with procedural law (BNSS) which dictates enforcement mechanics."
    },
    {
        "term": "Suit",
        "term_hi": "दीवानी मुकदमा",
        "term_mr": "दिवाणी दावा",
        "category": "Civil & Writs",
        "statute_ref": "CPC Section 9",
        "definition": "A formal civil proceeding instituted in a court of law by presentation of a plaint.",
        "practical_note": "Commenced by filing plaint accompanied by affidavit and court fee."
    },
    {
        "term": "Summons",
        "term_hi": "समन / बुलावा पत्र",
        "term_mr": "समन्स (हजर राहण्याचा हुकूम)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Sections 63-71 BNSS",
        "definition": "A court order commanding a specified person to appear before the court to answer a complaint or give evidence.",
        "practical_note": "Can be served electronically or via police officer under BNSS."
    },
    {
        "term": "Surety",
        "term_hi": "ज़मानतदार / प्रतिभू",
        "term_mr": "जामीनदार",
        "category": "Sentencing & Bail",
        "statute_ref": "Sections 480-492 BNSS",
        "definition": "A person who undertakes legal responsibility that the accused will appear for hearings, backed by bond money.",
        "practical_note": "If accused absconds, the surety bond is forfeited under Sec 491 BNSS."
    },
    {
        "term": "Testimony",
        "term_hi": "गवाही / बयान",
        "term_mr": "साक्ष / जबानी पुरावा",
        "category": "Evidence & Burden of Proof",
        "statute_ref": "Bharatiya Sakshya Adhiniyam 2023",
        "definition": "Oral evidence presented under solemn oath or affirmation by a witness in court.",
        "practical_note": "Recorded verbatim by or under direction of the judge."
    },
    {
        "term": "Theft",
        "term_hi": "चोरी",
        "term_mr": "चोरी",
        "category": "Crimes & Penal Offence",
        "statute_ref": "BNS Section 303 (earlier IPC 378 & 379)",
        "definition": "Dishonest removal of moveable property out of possession of any person without consent.",
        "practical_note": "Cognizable, non-bailable, punishable with up to 3 years imprisonment or fine or community service."
    },
    {
        "term": "Tort",
        "term_hi": "अपकृत्य / सिविल क्षति",
        "term_mr": "अपकृत्य (दिवाणी चूक)",
        "category": "Civil & Writs",
        "statute_ref": "Law of Torts",
        "definition": "A civil wrong independent of contract causing harm or injury for which the remedy is an action for unliquidated damages.",
        "practical_note": "Examples include negligence, assault, false imprisonment, and nuisance."
    },
    {
        "term": "Transcript",
        "term_hi": "प्रतिलिपि / नकल",
        "term_mr": "कायदेशीर प्रतिलेख (नक्कल)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Court Records",
        "definition": "An official written verbatim record of court proceedings or audio/video recordings.",
        "practical_note": "Certified copies issued to parties for appeals."
    },
    {
        "term": "Trial",
        "term_hi": "मुकदमा / विचारण",
        "term_mr": "खटला (न्यायालयीन सुनावणी)",
        "category": "Court & Trial Procedure",
        "statute_ref": "BNSS Chapters XIX to XXII",
        "definition": "A judicial examination of issues between parties before a competent court to determine guilt or innocence.",
        "practical_note": "Stages: Framing of charge, prosecution evidence, 351 statement, defence evidence, judgment."
    },
    {
        "term": "Tribunals",
        "term_hi": "अधिकरण / ट्रिब्यूनल",
        "term_mr": "लवाद / न्यायाधिकरण",
        "category": "Court & Trial Procedure",
        "statute_ref": "Constitution Art 323A & 323B",
        "definition": "Specialized quasi-judicial dispute resolution bodies created for specific domains (e.g. NGT, NCLT, CAT, MACT).",
        "practical_note": "Follow principles of natural justice without rigid adherence to CPC technicalities."
    },
    {
        "term": "Vakalatnama",
        "term_hi": "वकालतनामा",
        "term_mr": "वकिलीपत्र (वकालतनामा)",
        "category": "Court & Trial Procedure",
        "statute_ref": "Advocates Act / Power of Attorney Act",
        "definition": "A written document authorizing an advocate to represent, plead, and act on behalf of a litigant in court.",
        "practical_note": "Affixed with court fee stamps and advocate welfare fund stamps."
    },
    {
        "term": "Waiver",
        "term_hi": "अधित्याग / हक़ छोड़ना",
        "term_mr": "हक्कत्याग",
        "category": "Civil & Writs",
        "statute_ref": "Law of Contracts & Evidence",
        "definition": "The voluntary and intentional surrender of a known legal right, claim, or privilege.",
        "practical_note": "Fundamental rights under the Indian Constitution cannot be waived (Basheshar Nath doctrine)."
    },
    {
        "term": "Written statement",
        "term_hi": "लिखित बयान / जवाब-दावा",
        "term_mr": "कैफियत (लेखी जबाब)",
        "category": "Civil & Writs",
        "statute_ref": "CPC Order 8 Rule 1",
        "definition": "A formal statement of defence filed by the defendant countering, admitting, or denying allegations of the plaint.",
        "practical_note": "Must be filed within 30 to 90 days from receipt of summons."
    },
    {
        "term": "Writs",
        "term_hi": "संवैधानिक रिट याचिकाएं",
        "term_mr": "घटनात्मक प्राधिलेख (रिट्स)",
        "category": "Civil & Writs",
        "statute_ref": "Articles 32 and 226 of the Constitution of India",
        "definition": "Formal written orders issued by the Supreme Court or High Courts commanding public authorities to act or refrain from acting to enforce fundamental rights.",
        "practical_note": "Five recognized types: Mandamus, Habeas Corpus, Prohibition, Quo Warranto, and Certiorari."
    },
    {
        "term": "Writ of Mandamus",
        "term_hi": "परमादेश रिट",
        "term_mr": "परमादेश (मँडेमस)",
        "category": "Civil & Writs",
        "statute_ref": "Articles 32 & 226 of Constitution",
        "definition": "A judicial command issued to a public official, tribunal, or lower court commanding them to perform a mandatory statutory duty required by law.",
        "practical_note": "E.g., directing police to register an FIR when statutory duty was refused."
    },
    {
        "term": "Writ of Habeas Corpus",
        "term_hi": "बंदी प्रत्यक्षीकरण रिट",
        "term_mr": "हेबियस कॉर्पस (अवैध अटकेविरुद्ध हुकूम)",
        "category": "Civil & Writs",
        "statute_ref": "Articles 32 & 226 of Constitution",
        "definition": "An urgent court order commanding authorities who have restrained a person to produce them in court to determine whether custody is lawful.",
        "practical_note": "Most potent remedy against arbitrary police detention or missing persons in custody."
    },
    {
        "term": "Writ of Prohibition",
        "term_hi": "प्रतिषेध रिट",
        "term_mr": "प्रतिषेध प्राधिलेख",
        "category": "Civil & Writs",
        "statute_ref": "Articles 32 & 226 of Constitution",
        "definition": "An extraordinary writ issued by a higher court commanding an inferior court or tribunal to stop proceedings beyond its jurisdiction.",
        "practical_note": "Issued while proceedings are pending to prevent excess of jurisdiction."
    },
    {
        "term": "Writ of Quo Warranto",
        "term_hi": "अधिकार पृच्छा रिट",
        "term_mr": "अधिकारपृच्छा (को वॉरंटो)",
        "category": "Civil & Writs",
        "statute_ref": "Articles 32 & 226 of Constitution",
        "definition": "A writ issued asking an individual 'by what authority' they hold a public office to prevent illegal usurpation of public office.",
        "practical_note": "Ousts individuals occupying constitutional or statutory positions without lawful eligibility."
    },
    {
        "term": "Writ of Certiorari",
        "term_hi": "उत्प्रेषण रिट",
        "term_mr": "उत्प्रेषण प्राधिलेख (सर्टिओरारी)",
        "category": "Civil & Writs",
        "statute_ref": "Articles 32 & 226 of Constitution",
        "definition": "A writ issued by High Court or Supreme Court to quash an order already passed by an inferior court or tribunal in excess of jurisdiction or violating natural justice.",
        "practical_note": "Corrects completed jurisdictional errors and quashes defective orders."
    }
]

def search_glossary(query: str = "", category: str = "", limit: int = 50):
    """
    Search legal glossary by term name, definition, or category.
    """
    q = query.strip().lower()
    c = category.strip().lower()
    results = []

    for item in LEGAL_GLOSSARY:
        if c and c != "all" and item.get("category", "").lower() != c:
            continue
        if not q:
            results.append(item)
        else:
            term = item.get("term", "").lower()
            term_hi = item.get("term_hi", "").lower()
            term_mr = item.get("term_mr", "").lower()
            desc = item.get("definition", "").lower()
            ref = item.get("statute_ref", "").lower()
            note = item.get("practical_note", "").lower()

            if q in term or q in term_hi or q in term_mr or q in desc or q in ref or q in note:
                results.append(item)

        if len(results) >= limit:
            break

    return results

def get_categories():
    """Returns unique list of legal categories."""
    cats = sorted(list(set([x.get("category", "General") for x in LEGAL_GLOSSARY])))
    return cats
