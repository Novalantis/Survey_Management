import 'package:flutter/material.dart';
import '../../../models/survey/question_model.dart';
import 'package:google_fonts/google_fonts.dart';

class TextQuestionWidget extends StatefulWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;

  const TextQuestionWidget({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
  });

  @override
  State<TextQuestionWidget> createState() => _TextQuestionWidgetState();
}

class _TextQuestionWidgetState extends State<TextQuestionWidget> {
  late TextEditingController _controller;

  @override
  void initState() {
    super.initState();
    _controller = TextEditingController(text: widget.initialValue?.toString() ?? '');
  }

  @override
  void dispose() {
    _controller.dispose();
    super.initState();
  }

  @override
  Widget build(BuildContext context) {
    final isNumeric = widget.question.type == 'numeric' || 
                      (widget.question.metadata?['is_numeric'] == true);
    final isTextArea = widget.question.type == 'textarea';

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  widget.question.text,
                  style: GoogleFonts.outfit(
                    fontSize: 18,
                    fontWeight: FontWeight.w600,
                    color: const Color(0xFF1A1C1E),
                  ),
                ),
              ),
              if (widget.question.required)
                const Text(
                  ' *',
                  style: TextStyle(color: Colors.red, fontSize: 18),
                ),
            ],
          ),
          const SizedBox(height: 16),
          TextField(
            controller: _controller,
            onChanged: widget.onChanged,
            keyboardType: isNumeric ? TextInputType.number : (isTextArea ? TextInputType.multiline : TextInputType.text),
            maxLines: isTextArea ? 5 : 1,
            style: GoogleFonts.outfit(fontSize: 16),
            decoration: InputDecoration(
              hintText: 'Enter your answer here...',
              hintStyle: GoogleFonts.outfit(color: Colors.grey),
              filled: true,
              fillColor: const Color(0xFFF1F4F9),
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: BorderSide.none,
              ),
              focusedBorder: OutlineInputBorder(
                borderRadius: BorderRadius.circular(12),
                borderSide: const BorderSide(color: Color(0xFF6750A4), width: 2),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
