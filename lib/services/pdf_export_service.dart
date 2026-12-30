import 'dart:typed_data';
import 'package:pdf/pdf.dart';
import 'package:pdf/widgets.dart' as pw;
import 'package:printing/printing.dart';
import '../models/fir_model.dart';

/// Service to generate and print/export official Indian Police FORM-IF1 FIR document
/// under Section 173 Bharatiya Nagarik Suraksha Sanhita (BNSS), 2023.
class PdfExportService {
  static Future<Uint8List> generateFirPdf(FirReport fir) async {
    final pdf = pw.Document();

    pdf.addPage(
      pw.Page(
        pageFormat: PdfPageFormat.a4,
        margin: const pw.EdgeInsets.all(32),
        build: (pw.Context context) {
          return pw.Column(
            crossAxisAlignment: pw.CrossAxisAlignment.start,
            children: [
              // Header
              pw.Container(
                decoration: pw.BoxDecoration(
                  border: pw.Border.all(color: PdfColors.black, width: 1.5),
                  color: PdfColors.grey100,
                ),
                padding: const pw.EdgeInsets.all(10),
                child: pw.Column(
                  children: [
                    pw.Center(
                      child: pw.Text(
                        'POLICE DEPARTMENT — INTEGRATED FORM (IF-1)',
                        style: pw.TextStyle(
                          fontSize: 14,
                          fontWeight: pw.FontWeight.bold,
                        ),
                      ),
                    ),
                    pw.SizedBox(height: 3),
                    pw.Center(
                      child: pw.Text(
                        'FIRST INFORMATION REPORT (FIR)',
                        style: pw.TextStyle(
                          fontSize: 16,
                          fontWeight: pw.FontWeight.bold,
                          color: PdfColors.red900,
                        ),
                      ),
                    ),
                    pw.SizedBox(height: 2),
                    pw.Center(
                      child: pw.Text(
                        '(Under Section 173 Bharatiya Nagarik Suraksha Sanhita, 2023)',
                        style: const pw.TextStyle(
                          fontSize: 10,
                          color: PdfColors.grey800,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              pw.SizedBox(height: 10),

              // Admin Metadata Table
              pw.Table(
                border: pw.TableBorder.all(color: PdfColors.grey600),
                children: [
                  pw.TableRow(
                    children: [
                      _buildTableCell('1. District: ${fir.district}', isBold: true),
                      _buildTableCell('Police Station: ${fir.policeStation}', isBold: true),
                      _buildTableCell('FIR No: ${fir.firNumber}', isBold: true),
                    ],
                  ),
                  pw.TableRow(
                    children: [
                      _buildTableCell('Year: 2024'),
                      _buildTableCell('Date & Time Filed: ${fir.dateTimeFiled.isNotEmpty ? fir.dateTimeFiled : "Auto-logged"}'),
                      _buildTableCell('Status: Registered (BNSS 173)'),
                    ],
                  ),
                ],
              ),
              pw.SizedBox(height: 8),

              // Section 2: Acts & Sections (BNS 2023)
              pw.Container(
                decoration: pw.BoxDecoration(
                  border: pw.Border(
                    top: pw.BorderSide(color: PdfColors.grey600, width: 0.5),
                  ),
                ),
                padding: const pw.EdgeInsets.symmetric(vertical: 4),
                child: pw.Column(
                  crossAxisAlignment: pw.CrossAxisAlignment.start,
                  children: [
                    pw.Text(
                      '2. Act & Sections (Bharatiya Nyaya Sanhita, 2023):',
                      style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 10),
                    ),
                    pw.SizedBox(height: 2),
                    pw.Container(
                      padding: const pw.EdgeInsets.all(6),
                      decoration: pw.BoxDecoration(
                        color: PdfColors.amber50,
                        border: pw.Border.all(color: PdfColors.amber800, width: 0.8),
                      ),
                      child: pw.Row(
                        children: [
                          pw.Text(
                            'Applicable Sections: ',
                            style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 10),
                          ),
                          pw.Text(
                            fir.actAndSections.isNotEmpty ? fir.actAndSections : 'BNS 303(2)',
                            style: pw.TextStyle(
                              fontWeight: pw.FontWeight.bold,
                              fontSize: 10,
                              color: PdfColors.red900,
                            ),
                          ),
                          pw.Spacer(),
                          pw.Text(
                            'Nature: ${fir.natureOfOffence.isNotEmpty ? fir.natureOfOffence : "General"}',
                            style: const pw.TextStyle(fontSize: 10),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              pw.SizedBox(height: 6),

              // Section 3: Occurrence of Offence
              pw.Table(
                border: pw.TableBorder.all(color: PdfColors.grey600),
                children: [
                  pw.TableRow(
                    children: [
                      _buildTableCell('3. (a) Date of Occurrence:\n${fir.dateOfOccurrence.isNotEmpty ? fir.dateOfOccurrence : "Not specified"}'),
                      _buildTableCell('(b) Time of Occurrence:\n${fir.timeOfOccurrence.isNotEmpty ? fir.timeOfOccurrence : "Not specified"}'),
                      _buildTableCell('(c) Information Received at P.S.:\nImmediately on oral report'),
                    ],
                  ),
                ],
              ),
              pw.SizedBox(height: 6),

              // Section 5: Place of Occurrence
              pw.Table(
                border: pw.TableBorder.all(color: PdfColors.grey600),
                children: [
                  pw.TableRow(
                    children: [
                      _buildTableCell('5. (b) Place of Occurrence:\n${fir.placeOfOccurrence.isNotEmpty ? fir.placeOfOccurrence : "Reported in statement"}', isBold: true),
                      _buildTableCell('(c) Distance & Direction from P.S.:\nApprox. 1.5 KM South'),
                    ],
                  ),
                ],
              ),
              pw.SizedBox(height: 8),

              // Section 6: Complainant / Informant Details
              pw.Text(
                '6. Complainant / Informant Details:',
                style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 10),
              ),
              pw.SizedBox(height: 2),
              pw.Table(
                border: pw.TableBorder.all(color: PdfColors.grey600),
                children: [
                  pw.TableRow(
                    children: [
                      _buildTableCell('(a) Name: ${fir.complainantName.isNotEmpty ? fir.complainantName : "Not specified"}', isBold: true),
                      _buildTableCell('(b) Gender: ${fir.gender.isNotEmpty ? fir.gender : "Not specified"}'),
                      _buildTableCell('(c) Father\'s/Husband\'s Name: ${fir.fatherOrHusbandName.isNotEmpty ? fir.fatherOrHusbandName : "Not specified"}'),
                    ],
                  ),
                  pw.TableRow(
                    children: [
                      _buildTableCell('(i) Occupation: ${fir.occupation.isNotEmpty ? fir.occupation : "Not specified"}'),
                      _buildTableCell('(l) Phone Number: ${fir.phone.isNotEmpty ? fir.phone : "Not specified"}', isBold: true),
                      _buildTableCell('(m) Nationality: Indian'),
                    ],
                  ),
                  pw.TableRow(
                    children: [
                      _buildTableCell('(j) Address: ${fir.address.isNotEmpty ? fir.address : "Not specified"}', colSpan: 3),
                    ],
                  ),
                ],
              ),
              pw.SizedBox(height: 8),

              // Section 12: First Information Contents
              pw.Text(
                '12. First Information Contents (Spoken Statement / Written Oral Complaint):',
                style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 10),
              ),
              pw.SizedBox(height: 3),
              pw.Container(
                width: double.infinity,
                padding: const pw.EdgeInsets.all(8),
                decoration: pw.BoxDecoration(
                  border: pw.Border.all(color: PdfColors.grey700),
                  color: PdfColors.grey50,
                ),
                child: pw.Text(
                  fir.firContents.isNotEmpty
                      ? fir.firContents
                      : 'No spoken transcript entered.',
                  style: const pw.TextStyle(fontSize: 9, lineSpacing: 1.5),
                ),
              ),
              pw.Spacer(),

              // Signatures Footer
              pw.Divider(thickness: 1),
              pw.Row(
                mainAxisAlignment: pw.MainAxisAlignment.spaceBetween,
                children: [
                  pw.Column(
                    crossAxisAlignment: pw.CrossAxisAlignment.start,
                    children: [
                      pw.Text('Signature / Thumb Impression of Informant',
                          style: const pw.TextStyle(fontSize: 8)),
                      pw.SizedBox(height: 18),
                      pw.Text('(${fir.complainantName.isNotEmpty ? fir.complainantName : "Complainant"})',
                          style: pw.TextStyle(fontSize: 8, fontWeight: pw.FontWeight.bold)),
                    ],
                  ),
                  pw.Column(
                    crossAxisAlignment: pw.CrossAxisAlignment.end,
                    children: [
                      pw.Text('Signature of Station House Officer (SHO)',
                          style: const pw.TextStyle(fontSize: 8)),
                      pw.SizedBox(height: 18),
                      pw.Text('Inspector of Police, ${fir.policeStation}',
                          style: pw.TextStyle(fontSize: 8, fontWeight: pw.FontWeight.bold)),
                    ],
                  ),
                ],
              ),
            ],
          );
        },
      ),
    );

    return pdf.save();
  }

  static Future<void> printOrExport(FirReport fir) async {
    final pdfData = await generateFirPdf(fir);
    await Printing.layoutPdf(
      onLayout: (PdfPageFormat format) async => pdfData,
      name: 'FIR_${fir.firNumber.replaceAll('/', '_')}.pdf',
    );
  }

  static pw.Widget _buildTableCell(String text, {bool isBold = false, int colSpan = 1}) {
    return pw.Padding(
      padding: const pw.EdgeInsets.all(5),
      child: pw.Text(
        text,
        style: pw.TextStyle(
          fontSize: 9,
          fontWeight: isBold ? pw.FontWeight.bold : pw.FontWeight.normal,
        ),
      ),
    );
  }
}
