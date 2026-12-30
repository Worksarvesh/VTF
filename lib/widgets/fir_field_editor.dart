import 'package:flutter/material.dart';
import '../models/fir_model.dart';

/// Official Indian Police FORM-IF1 Section-numbered Field Editor.
/// All fields are editable TextFormFields with clear focus indicators,
/// allowing the police officer to inspect, correct, and validate extracted data.
class FirFieldEditor extends StatelessWidget {
  final FirReport fir;
  final VoidCallback onFieldChanged;

  const FirFieldEditor({
    super.key,
    required this.fir,
    required this.onFieldChanged,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: const Color(0xFF37474F), width: 1.5),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.05),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Official Header
          _buildOfficialHeader(),

          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Nature of Offence Badge
                _buildNatureOfOffenceBadge(),
                const SizedBox(height: 16),

                // Section 2: Acts & Sections (BNS 2023)
                _buildSectionCard(
                  sectionNumber: 'Section 2(i)',
                  title: 'Act & Sections (Bharatiya Nyaya Sanhita, 2023)',
                  icon: Icons.gavel,
                  headerColor: const Color(0xFFB71C1C),
                  child: Column(
                    children: [
                      _buildTextField(
                        label: 'Acts & Sections (BNS 2023)',
                        value: fir.actAndSections,
                        hint: 'e.g. BNS 304, BNS 351 (Snatching & Intimidation)',
                        prefixIcon: Icons.balance,
                        onChanged: (val) {
                          fir.actAndSections = val;
                          onFieldChanged();
                        },
                      ),
                      const SizedBox(height: 6),
                      Text(
                        'Mandatory under BNSS Sec 173: Cite BNS 2023 sections only (IPC is repealed).',
                        style: TextStyle(
                          fontSize: 11,
                          color: Colors.red.shade900,
                          fontStyle: FontStyle.italic,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),

                // Section 3: Occurrence of Offence (Date & Time)
                _buildSectionCard(
                  sectionNumber: 'Section 3(a)',
                  title: 'Occurrence of Offence',
                  icon: Icons.calendar_today,
                  headerColor: const Color(0xFF0D47A1),
                  child: Row(
                    children: [
                      Expanded(
                        child: _buildTextField(
                          label: '3(a) Date of Occurrence',
                          value: fir.dateOfOccurrence,
                          hint: 'e.g. 10th September 2024',
                          prefixIcon: Icons.event,
                          onChanged: (val) {
                            fir.dateOfOccurrence = val;
                            onFieldChanged();
                          },
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _buildTextField(
                          label: '3(a) Time of Occurrence',
                          value: fir.timeOfOccurrence,
                          hint: 'e.g. 8:30 PM / शाम 8:30 बजे',
                          prefixIcon: Icons.access_time,
                          onChanged: (val) {
                            fir.timeOfOccurrence = val;
                            onFieldChanged();
                          },
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),

                // Section 5: Place of Occurrence
                _buildSectionCard(
                  sectionNumber: 'Section 5(b)',
                  title: 'Place of Occurrence',
                  icon: Icons.location_on,
                  headerColor: const Color(0xFF0D47A1),
                  child: _buildTextField(
                    label: '5(b) Place of Occurrence',
                    value: fir.placeOfOccurrence,
                    hint: 'e.g. near Rajiv Gandhi Circle, Banjara Hills',
                    prefixIcon: Icons.pin_drop,
                    onChanged: (val) {
                      fir.placeOfOccurrence = val;
                      onFieldChanged();
                    },
                  ),
                ),
                const SizedBox(height: 16),

                // Section 6: Complainant / Informant Details
                _buildSectionCard(
                  sectionNumber: 'Section 6',
                  title: 'Complainant / Informant Details',
                  icon: Icons.person,
                  headerColor: const Color(0xFF1B5E20),
                  child: Column(
                    children: [
                      Row(
                        children: [
                          Expanded(
                            flex: 2,
                            child: _buildTextField(
                              label: '6(a) Complainant Name',
                              value: fir.complainantName,
                              hint: 'e.g. Ramesh Kumar',
                              prefixIcon: Icons.badge,
                              onChanged: (val) {
                                fir.complainantName = val;
                                onFieldChanged();
                              },
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            flex: 1,
                            child: _buildTextField(
                              label: '6(b) Gender',
                              value: fir.gender,
                              hint: 'Male / Female',
                              prefixIcon: Icons.transgender,
                              onChanged: (val) {
                                fir.gender = val;
                                onFieldChanged();
                              },
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Row(
                        children: [
                          Expanded(
                            child: _buildTextField(
                              label: "6(c) Father's / Husband's Name",
                              value: fir.fatherOrHusbandName,
                              hint: 'e.g. Suresh Kumar',
                              prefixIcon: Icons.family_restroom,
                              onChanged: (val) {
                                fir.fatherOrHusbandName = val;
                                onFieldChanged();
                              },
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: _buildTextField(
                              label: '6(i) Occupation',
                              value: fir.occupation,
                              hint: 'e.g. Software Engineer / शिक्षक',
                              prefixIcon: Icons.work,
                              onChanged: (val) {
                                fir.occupation = val;
                                onFieldChanged();
                              },
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Row(
                        children: [
                          Expanded(
                            flex: 2,
                            child: _buildTextField(
                              label: '6(j) Address',
                              value: fir.address,
                              hint: 'e.g. Flat 402, Green Valley Apts, Hyderabad',
                              prefixIcon: Icons.home,
                              onChanged: (val) {
                                fir.address = val;
                                onFieldChanged();
                              },
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            flex: 1,
                            child: _buildTextField(
                              label: '6(l) Phone Number',
                              value: fir.phone,
                              hint: '10 digits (e.g. 9876543210)',
                              prefixIcon: Icons.phone,
                              keyboardType: TextInputType.phone,
                              onChanged: (val) {
                                fir.phone = val;
                                onFieldChanged();
                              },
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),

                // Section 12: First Information Contents
                _buildSectionCard(
                  sectionNumber: 'Section 12',
                  title: 'First Information Contents (Full Spoken Complaint)',
                  icon: Icons.description,
                  headerColor: const Color(0xFF263238),
                  child: _buildTextField(
                    label: '12. FIR Statement / Complaint Narration',
                    value: fir.firContents,
                    hint: 'Full recorded transcript of oral complaint...',
                    prefixIcon: Icons.format_quote,
                    maxLines: 4,
                    onChanged: (val) {
                      fir.firContents = val;
                      onFieldChanged();
                    },
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildOfficialHeader() {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 16),
      decoration: const BoxDecoration(
        color: Color(0xFF102A43),
        borderRadius: BorderRadius.only(
          topLeft: Radius.circular(6),
          topRight: Radius.circular(6),
        ),
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Icon(Icons.shield, color: Color(0xFFFFD700), size: 24),
              const SizedBox(width: 8),
              Flexible(
                child: Text(
                  'FORM-IF1 (Integrated Form) — FIRST INFORMATION REPORT',
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 14,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 0.5,
                  ),
                  textAlign: TextAlign.center,
                ),
              ),
            ],
          ),
          const SizedBox(height: 4),
          const Text(
            '(Under Section 173 Bharatiya Nagarik Suraksha Sanhita, 2023)',
            style: TextStyle(color: Color(0xFFBCCCDC), fontSize: 11),
          ),
        ],
      ),
    );
  }

  Widget _buildNatureOfOffenceBadge() {
    final hasOffence = fir.natureOfOffence.isNotEmpty;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: hasOffence ? const Color(0xFFFFF3E0) : Colors.grey.shade100,
        borderRadius: BorderRadius.circular(6),
        border: Border.all(
          color: hasOffence ? const Color(0xFFE65100) : Colors.grey.shade400,
        ),
      ),
      child: Row(
        children: [
          Icon(
            hasOffence ? Icons.warning_amber_rounded : Icons.info_outline,
            color: hasOffence ? const Color(0xFFE65100) : Colors.grey.shade700,
            size: 20,
          ),
          const SizedBox(width: 8),
          const Text(
            'Nature of Offence: ',
            style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13),
          ),
          Expanded(
            child: Text(
              hasOffence ? fir.natureOfOffence : 'Auto-detected from spoken transcript',
              style: TextStyle(
                color: hasOffence ? const Color(0xFFBF360C) : Colors.grey.shade600,
                fontWeight: hasOffence ? FontWeight.bold : FontWeight.normal,
                fontSize: 13,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSectionCard({
    required String sectionNumber,
    required String title,
    required IconData icon,
    required Color headerColor,
    required Widget child,
  }) {
    return Container(
      decoration: BoxDecoration(
        border: Border.all(color: Colors.grey.shade300),
        borderRadius: BorderRadius.circular(6),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            decoration: BoxDecoration(
              color: headerColor.withValues(alpha: 0.08),
              borderRadius: const BorderRadius.only(
                topLeft: Radius.circular(5),
                topRight: Radius.circular(5),
              ),
              border: Border(bottom: BorderSide(color: headerColor.withValues(alpha: 0.3))),
            ),
            child: Row(
              children: [
                Icon(icon, size: 16, color: headerColor),
                const SizedBox(width: 6),
                Text(
                  sectionNumber,
                  style: TextStyle(
                    fontWeight: FontWeight.bold,
                    color: headerColor,
                    fontSize: 12,
                  ),
                ),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(
                    title,
                    style: const TextStyle(
                      fontWeight: FontWeight.w600,
                      fontSize: 12,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(12),
            child: child,
          ),
        ],
      ),
    );
  }

  Widget _buildTextField({
    required String label,
    required String value,
    required String hint,
    required IconData prefixIcon,
    required ValueChanged<String> onChanged,
    int maxLines = 1,
    TextInputType keyboardType = TextInputType.text,
  }) {
    return TextFormField(
      key: ValueKey(value), // Ensures text field updates when state updates
      initialValue: value,
      maxLines: maxLines,
      keyboardType: keyboardType,
      onChanged: onChanged,
      decoration: InputDecoration(
        labelText: label,
        hintText: hint,
        prefixIcon: Icon(prefixIcon, size: 18, color: const Color(0xFF0D47A1)),
        isDense: true,
        contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(6)),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(6),
          borderSide: const BorderSide(color: Color(0xFF0D47A1), width: 2),
        ),
      ),
      style: const TextStyle(fontSize: 13),
    );
  }
}
