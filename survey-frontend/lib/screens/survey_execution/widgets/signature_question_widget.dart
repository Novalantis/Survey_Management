import 'dart:io';
import 'package:flutter/material.dart';
import 'package:signature/signature.dart';
import 'package:path_provider/path_provider.dart';
import 'package:provider/provider.dart';
import '../../../models/survey/question_model.dart';
import '../../../providers/survey_execution_provider.dart';
import 'package:google_fonts/google_fonts.dart';

class SignatureQuestionWidget extends StatefulWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;

  const SignatureQuestionWidget({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
  });

  @override
  State<SignatureQuestionWidget> createState() => _SignatureQuestionWidgetState();
}

class _SignatureQuestionWidgetState extends State<SignatureQuestionWidget> {
  late SignatureController _controller;
  bool _isSaved = false;

  @override
  void initState() {
    super.initState();
    _controller = SignatureController(
      penStrokeWidth: 3,
      penColor: Colors.black,
      exportBackgroundColor: Colors.white,
    );
    
    final provider = context.read<SurveyExecutionProvider>();
    if (provider.draft?.digitalSignatureUrl != null) {
      _isSaved = true;
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _saveSignature() async {
    if (_controller.isEmpty) return;

    final image = await _controller.toPngBytes();
    if (image != null) {
      final directory = await getApplicationDocumentsDirectory();
      final path = '${directory.path}/signature_${DateTime.now().millisecondsSinceEpoch}.png';
      final file = File(path);
      await file.writeAsBytes(image);

      if (mounted) {
        context.read<SurveyExecutionProvider>().updateSignature(path);
        setState(() {
          _isSaved = true;
        });
        widget.onChanged("signed");
      }
    }
  }

  @override
  Widget build(BuildContext context) {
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
          const SizedBox(height: 20),
          Container(
            decoration: BoxDecoration(
              border: Border.all(color: const Color(0xFFE1E2E9)),
              borderRadius: BorderRadius.circular(16),
            ),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(16),
              child: Signature(
                controller: _controller,
                height: 250,
                backgroundColor: const Color(0xFFF1F4F9),
              ),
            ),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              TextButton.icon(
                onPressed: () {
                  _controller.clear();
                  setState(() {
                    _isSaved = false;
                  });
                },
                icon: const Icon(Icons.clear, color: Colors.red),
                label: Text("Clear", style: GoogleFonts.outfit(color: Colors.red)),
              ),
              const Spacer(),
              ElevatedButton.icon(
                onPressed: _isSaved ? null : _saveSignature,
                icon: Icon(_isSaved ? Icons.check : Icons.save),
                label: Text(
                  _isSaved ? "Saved" : "Save Signature",
                  style: GoogleFonts.outfit(fontWeight: FontWeight.w600),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: _isSaved ? Colors.green : const Color(0xFF6750A4),
                  foregroundColor: Colors.white,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
