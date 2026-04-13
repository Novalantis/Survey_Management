import 'package:flutter/material.dart';
import '../../../models/survey/question_model.dart';
import 'package:google_fonts/google_fonts.dart';

class ChoiceQuestionWidget extends StatelessWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;
  final bool isMultiSelect;

  const ChoiceQuestionWidget({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
    required this.isMultiSelect,
  });

  @override
  Widget build(BuildContext context) {
    final selectedIds = isMultiSelect 
        ? (initialValue as List? ?? []) 
        : (initialValue != null ? [initialValue] : []);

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
          ...question.options.map((option) {
            final isSelected = selectedIds.contains(option.id);
            return GestureDetector(
              onTap: () {
                if (isMultiSelect) {
                  final newList = List.from(selectedIds);
                  if (isSelected) {
                    newList.remove(option.id);
                  } else {
                    newList.add(option.id);
                  }
                  onChanged(newList);
                } else {
                  onChanged(option.id);
                }
              },
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 200),
                margin: const EdgeInsets.only(bottom: 12),
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
                decoration: BoxDecoration(
                  color: isSelected ? const Color(0xFF6750A4).withOpacity(0.08) : Colors.white,
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(
                    color: isSelected ? const Color(0xFF6750A4) : const Color(0xFFE1E2E9),
                    width: isSelected ? 2 : 1,
                  ),
                ),
                child: Row(
                  children: [
                    Container(
                      width: 20,
                      height: 20,
                      decoration: BoxDecoration(
                        shape: isMultiSelect ? BoxShape.rectangle : BoxShape.circle,
                        borderRadius: isMultiSelect ? BorderRadius.circular(4) : null,
                        border: Border.all(
                          color: isSelected ? const Color(0xFF6750A4) : Colors.grey,
                          width: 2,
                        ),
                      ),
                      child: isSelected
                          ? Center(
                              child: Container(
                                width: 10,
                                height: 10,
                                decoration: BoxDecoration(
                                  color: const Color(0xFF6750A4),
                                  shape: isMultiSelect ? BoxShape.rectangle : BoxShape.circle,
                                  borderRadius: isMultiSelect ? BorderRadius.circular(2) : null,
                                ),
                              ),
                            )
                          : null,
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: Text(
                        option.text,
                        style: GoogleFonts.outfit(
                          fontSize: 16,
                          fontWeight: isSelected ? FontWeight.w500 : FontWeight.normal,
                          color: isSelected ? const Color(0xFF6750A4) : Colors.black87,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            );
          }),
        ],
      ),
    );
  }
}
