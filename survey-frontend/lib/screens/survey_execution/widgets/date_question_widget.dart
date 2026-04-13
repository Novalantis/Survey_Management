import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../../../models/survey/question_model.dart';
import 'package:google_fonts/google_fonts.dart';

class DateQuestionWidget extends StatelessWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;

  const DateQuestionWidget({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    DateTime? selectedDate;
    if (initialValue != null) {
      if (initialValue is DateTime) {
        selectedDate = initialValue;
      } else {
        selectedDate = DateTime.tryParse(initialValue.toString());
      }
    }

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
          const SizedBox(height: 20),
          GestureDetector(
            onTap: () async {
              final DateTime? picked = await showDatePicker(
                context: context,
                initialDate: selectedDate ?? DateTime.now(),
                firstDate: DateTime(1900),
                lastDate: DateTime(2101),
                builder: (context, child) {
                  return Theme(
                    data: Theme.of(context).copyWith(
                      colorScheme: const ColorScheme.light(
                        primary: Color(0xFF6750A4),
                        onPrimary: Colors.white,
                        onSurface: Colors.black87,
                      ),
                    ),
                    child: child!,
                  );
                },
              );
              if (picked != null) {
                onChanged(DateFormat('yyyy-MM-dd').format(picked));
              }
            },
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
              decoration: BoxDecoration(
                color: const Color(0xFFF1F4F9),
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: const Color(0xFFE1E2E9)),
              ),
              child: Row(
                children: [
                  const Icon(Icons.calendar_today_outlined, color: Color(0xFF6750A4), size: 20),
                  const SizedBox(width: 12),
                  Text(
                    selectedDate != null
                        ? DateFormat('MMMM dd, yyyy').format(selectedDate)
                        : "Select Date",
                    style: GoogleFonts.outfit(
                      fontSize: 16,
                      color: selectedDate != null ? Colors.black87 : Colors.grey,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
