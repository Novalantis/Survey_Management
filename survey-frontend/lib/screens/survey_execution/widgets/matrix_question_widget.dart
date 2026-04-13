import 'package:flutter/material.dart';
import '../../../models/survey/question_model.dart';
import 'package:google_fonts/google_fonts.dart';

class MatrixQuestionWidget extends StatelessWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;

  const MatrixQuestionWidget({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    final rows = (question.metadata?['rows'] as List?) ?? [];
    final columns = (question.metadata?['columns'] as List?) ?? [];
    final currentAnswers = (initialValue as List? ?? []);

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  question.text,
                  style: GoogleFonts.outfit(
                    fontSize: 18,
                    fontWeight: FontWeight.w600,
                    color: const Color(0xFF1A1C1E),
                  ),
                ),
              ),
              if (question.required)
                const Text(
                  ' *',
                  style: TextStyle(color: Colors.red, fontSize: 18),
                ),
            ],
          ),
          const SizedBox(height: 24),
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: DataTable(
              columnSpacing: 24,
              horizontalMargin: 0,
              columns: [
                const DataColumn(label: Text('')),
                ...columns.map((col) => DataColumn(
                  label: Text(
                    col.toString(),
                    style: GoogleFonts.outfit(fontWeight: FontWeight.w500),
                  ),
                )),
              ],
              rows: rows.asMap().entries.map((entry) {
                final rowIndex = entry.key;
                final rowLabel = entry.value.toString();
                
                // Find existing answer for this row
                final rowAnswer = currentAnswers.firstWhere(
                  (a) => a['row_index'] == rowIndex,
                  orElse: () => null,
                );

                return DataRow(
                  cells: [
                    DataCell(Text(
                      rowLabel,
                      style: GoogleFonts.outfit(fontWeight: FontWeight.w500),
                    )),
                    ...columns.asMap().entries.map((colEntry) {
                      final colIndex = colEntry.key;
                      final isSelected = rowAnswer != null && rowAnswer['column_index'] == colIndex;

                      return DataCell(
                        Radio<int>(
                          value: colIndex,
                          groupValue: rowAnswer != null ? rowAnswer['column_index'] : null,
                          activeColor: const Color(0xFF6750A4),
                          onChanged: (value) {
                            final newList = List.from(currentAnswers);
                            newList.removeWhere((a) => a['row_index'] == rowIndex);
                            newList.add({
                              'row_index': rowIndex,
                              'column_index': value,
                              'row_label': rowLabel,
                              'column_label': colEntry.value.toString(),
                            });
                            onChanged(newList);
                          },
                        ),
                      );
                    }),
                  ],
                );
              }).toList(),
            ),
          ),
        ],
      ),
    );
  }
}
