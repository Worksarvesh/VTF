import 'dart:convert';

/// Represents the FORM-IF1 First Information Report under Section 173 BNSS.
/// Offence citations must adhere strictly to Bharatiya Nyaya Sanhita (BNS), 2023.
class FirReport {
  // Administrative Header Fields
  String firNumber;
  String district;
  String policeStation;
  String dateTimeFiled;

  // Section 2(i): Acts & Sections (BNS 2023)
  String actAndSections;

  // Nature of Offence (derived from BNS match)
  String natureOfOffence;

  // Section 3(a): Occurrence of Offence
  String dateOfOccurrence;
  String timeOfOccurrence;

  // Section 5(b): Place of Occurrence
  String placeOfOccurrence;

  // Section 6: Complainant / Informant Details
  String complainantName; // 6(a)
  String gender; // 6(b)
  String fatherOrHusbandName; // 6(c)
  String occupation; // 6(i)
  String address; // 6(j)
  String phone; // 6(l)

  // Section 12: First Information Contents
  String firContents;

  FirReport({
    this.firNumber = '0142/2024',
    this.district = 'Central District',
    this.policeStation = 'Gandhi Nagar P.S.',
    this.dateTimeFiled = '',
    this.actAndSections = '',
    this.natureOfOffence = '',
    this.dateOfOccurrence = '',
    this.timeOfOccurrence = '',
    this.placeOfOccurrence = '',
    this.complainantName = '',
    this.gender = '',
    this.fatherOrHusbandName = '',
    this.occupation = '',
    this.address = '',
    this.phone = '',
    this.firContents = '',
  });

  FirReport copyWith({
    String? firNumber,
    String? district,
    String? policeStation,
    String? dateTimeFiled,
    String? actAndSections,
    String? natureOfOffence,
    String? dateOfOccurrence,
    String? timeOfOccurrence,
    String? placeOfOccurrence,
    String? complainantName,
    String? gender,
    String? fatherOrHusbandName,
    String? occupation,
    String? address,
    String? phone,
    String? firContents,
  }) {
    return FirReport(
      firNumber: firNumber ?? this.firNumber,
      district: district ?? this.district,
      policeStation: policeStation ?? this.policeStation,
      dateTimeFiled: dateTimeFiled ?? this.dateTimeFiled,
      actAndSections: actAndSections ?? this.actAndSections,
      natureOfOffence: natureOfOffence ?? this.natureOfOffence,
      dateOfOccurrence: dateOfOccurrence ?? this.dateOfOccurrence,
      timeOfOccurrence: timeOfOccurrence ?? this.timeOfOccurrence,
      placeOfOccurrence: placeOfOccurrence ?? this.placeOfOccurrence,
      complainantName: complainantName ?? this.complainantName,
      gender: gender ?? this.gender,
      fatherOrHusbandName: fatherOrHusbandName ?? this.fatherOrHusbandName,
      occupation: occupation ?? this.occupation,
      address: address ?? this.address,
      phone: phone ?? this.phone,
      firContents: firContents ?? this.firContents,
    );
  }

  void clear() {
    actAndSections = '';
    natureOfOffence = '';
    dateOfOccurrence = '';
    timeOfOccurrence = '';
    placeOfOccurrence = '';
    complainantName = '';
    gender = '';
    fatherOrHusbandName = '';
    occupation = '';
    address = '';
    phone = '';
    firContents = '';
  }

  Map<String, dynamic> toMap() {
    return {
      'firNumber': firNumber,
      'district': district,
      'policeStation': policeStation,
      'dateTimeFiled': dateTimeFiled,
      'actsAndSectionsBNS': actAndSections,
      'natureOfOffence': natureOfOffence,
      'occurrenceDate': dateOfOccurrence,
      'occurrenceTime': timeOfOccurrence,
      'placeOfOccurrence': placeOfOccurrence,
      'complainantName_6a': complainantName,
      'complainantGender_6b': gender,
      'fatherOrHusbandName_6c': fatherOrHusbandName,
      'occupation_6i': occupation,
      'address_6j': address,
      'phone_6l': phone,
      'firContents_12': firContents,
    };
  }

  String toJson() => const JsonEncoder.withIndent('  ').convert(toMap());

  factory FirReport.fromMap(Map<String, dynamic> map) {
    return FirReport(
      firNumber: map['firNumber'] ?? '0142/2024',
      district: map['district'] ?? 'Central District',
      policeStation: map['policeStation'] ?? 'Gandhi Nagar P.S.',
      dateTimeFiled: map['dateTimeFiled'] ?? '',
      actAndSections: map['actsAndSectionsBNS'] ?? '',
      natureOfOffence: map['natureOfOffence'] ?? '',
      dateOfOccurrence: map['occurrenceDate'] ?? '',
      timeOfOccurrence: map['occurrenceTime'] ?? '',
      placeOfOccurrence: map['placeOfOccurrence'] ?? '',
      complainantName: map['complainantName_6a'] ?? '',
      gender: map['complainantGender_6b'] ?? '',
      fatherOrHusbandName: map['fatherOrHusbandName_6c'] ?? '',
      occupation: map['occupation_6i'] ?? '',
      address: map['address_6j'] ?? '',
      phone: map['phone_6l'] ?? '',
      firContents: map['firContents_12'] ?? '',
    );
  }
}
