import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../../../models/survey/question_model.dart';
import 'package:google_fonts/google_fonts.dart';

class MediaQuestionWidget extends StatefulWidget {
  final QuestionModel question;
  final dynamic initialValue;
  final Function(dynamic) onChanged;

  const MediaQuestionWidget({
    super.key,
    required this.question,
    required this.initialValue,
    required this.onChanged,
  });

  @override
  State<MediaQuestionWidget> createState() => _MediaQuestionWidgetState();
}

class _MediaQuestionWidgetState extends State<MediaQuestionWidget> {
  final ImagePicker _picker = ImagePicker();
  File? _selectedFile;

  @override
  void initState() {
    super.initState();
    if (widget.initialValue is Map && widget.initialValue.containsKey('local_path')) {
      _selectedFile = File(widget.initialValue['local_path']);
    }
  }

  Future<void> _pickImage(ImageSource source) async {
    final XFile? image = await _picker.pickImage(source: source);
    if (image != null) {
      setState(() {
        _selectedFile = File(image.path);
      });
      widget.onChanged({
        'local_path': image.path,
        'file_name': image.name,
      });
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
          if (_selectedFile != null)
            Container(
              margin: const EdgeInsets.only(bottom: 20),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(16),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withOpacity(0.1),
                    blurRadius: 10,
                    offset: const Offset(0, 4),
                  ),
                ],
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(16),
                child: Stack(
                  children: [
                    Image.file(
                      _selectedFile!,
                      height: 200,
                      width: double.infinity,
                      fit: BoxFit.cover,
                    ),
                    Positioned(
                      top: 8,
                      right: 8,
                      child: GestureDetector(
                        onTap: () {
                          setState(() {
                            _selectedFile = null;
                          });
                          widget.onChanged(null);
                        },
                        child: Container(
                          padding: const EdgeInsets.all(4),
                          decoration: const BoxDecoration(
                            color: Colors.black54,
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(Icons.close, color: Colors.white, size: 20),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          Row(
            children: [
              Expanded(
                child: _MediaButton(
                  onTap: () => _pickImage(ImageSource.camera),
                  icon: Icons.camera_alt_outlined,
                  label: 'Take Photo',
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: _MediaButton(
                  onTap: () => _pickImage(ImageSource.gallery),
                  icon: Icons.photo_library_outlined,
                  label: 'Gallery',
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _MediaButton extends StatelessWidget {
  final VoidCallback onTap;
  final IconData icon;
  final String label;

  const _MediaButton({
    required this.onTap,
    required this.icon,
    required this.label,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 16),
        decoration: BoxDecoration(
          color: const Color(0xFFF1F4F9),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: const Color(0xFFE1E2E9)),
        ),
        child: Column(
          children: [
            Icon(icon, color: const Color(0xFF6750A4)),
            const SizedBox(height: 8),
            Text(
              label,
              style: GoogleFonts.outfit(
                fontSize: 14,
                fontWeight: FontWeight.w500,
                color: const Color(0xFF6750A4),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
