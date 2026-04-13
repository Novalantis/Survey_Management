import 'dart:io';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../providers/survey_execution_provider.dart';
import '../../providers/review_provider.dart';

class ReviewScreen extends StatelessWidget {
  const ReviewScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final executionProvider = context.read<SurveyExecutionProvider>();
    final survey = executionProvider.currentSurvey!;
    final draft = executionProvider.draft!;

    return Scaffold(
      backgroundColor: const Color(0xFFF8FAFC),
      appBar: AppBar(
        title: Text('Review Submission', style: GoogleFonts.outfit(fontWeight: FontWeight.w600)),
        backgroundColor: Colors.white,
        foregroundColor: Colors.black,
        elevation: 0,
      ),
      body: Consumer<ReviewProvider>(
        builder: (context, reviewProvider, child) {
          final validationErrors = reviewProvider.validate(survey, draft);

          return Column(
            children: [
              if (reviewProvider.error != null)
                Container(
                  padding: const EdgeInsets.all(12),
                  color: Colors.red.shade50,
                  width: double.infinity,
                  child: Text(
                    reviewProvider.error!,
                    style: GoogleFonts.outfit(color: Colors.red, fontSize: 13),
                  ),
                ),
              Expanded(
                child: ListView(
                  padding: const EdgeInsets.all(16),
                  children: [
                    _buildSectionHeader("Response Details"),
                    _buildMetadataCard(draft),
                    const SizedBox(height: 16),
                    _buildSectionHeader("Questions"),
                    ...survey.questions.map((q) {
                      final answer = draft.answers[q.id];
                      final error = validationErrors[q.id];
                      return _buildQuestionReviewTile(context, q, answer, error);
                    }).toList(),
                  ],
                ),
              ),
              _buildBottomBar(context, reviewProvider, survey, draft, validationErrors),
            ],
          );
        },
      ),
    );
  }

  Widget _buildSectionHeader(String title) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12, left: 4),
      child: Text(
        title,
        style: GoogleFonts.outfit(
          fontSize: 14,
          fontWeight: FontWeight.w600,
          color: const Color(0xFF64748B),
          letterSpacing: 0.5,
        ),
      ),
    );
  }

  Widget _buildMetadataCard(dynamic draft) {
    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: const BorderSide(color: Color(0xFFE2E8F0)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            _buildInfoRow(Icons.location_on_outlined, "Location", 
              draft.latitude != null ? "${draft.latitude?.toStringAsFixed(4)}, ${draft.longitude?.toStringAsFixed(4)}" : "Not captured"),
            const Divider(height: 24),
            _buildInfoRow(Icons.history_edu_outlined, "Signature", 
              draft.digitalSignatureUrl != null ? "Captured (Local Path)" : "Missing"),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoRow(IconData icon, String label, String value) {
    return Row(
      children: [
        Icon(icon, size: 20, color: const Color(0xFF94A3B8)),
        const SizedBox(width: 12),
        Text(label, style: GoogleFonts.outfit(color: const Color(0xFF64748B), fontSize: 13)),
        const Spacer(),
        Text(value, style: GoogleFonts.outfit(fontWeight: FontWeight.w500, color: const Color(0xFF1E293B))),
      ],
    );
  }

  Widget _buildQuestionReviewTile(BuildContext context, dynamic q, dynamic answer, String? error) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: error != null ? Colors.red.shade200 : const Color(0xFFE2E8F0)),
      ),
      child: InkWell(
        onTap: () {
          context.read<SurveyExecutionProvider>().goToIndex(q.orderIndex);
          Navigator.pop(context); // Go back to player
        },
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: Text(
                      q.text,
                      style: GoogleFonts.outfit(
                        fontWeight: FontWeight.w500,
                        fontSize: 14,
                        color: const Color(0xFF1E293B),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  const Icon(Icons.edit_outlined, size: 18, color: Color(0xFF94A3B8)),
                ],
              ),
              const SizedBox(height: 8),
              _buildAnswerDisplay(q, answer),
              if (error != null)
                Padding(
                  padding: const EdgeInsets.only(top: 8),
                  child: Text(error, style: GoogleFonts.outfit(color: Colors.red, fontSize: 12)),
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildAnswerDisplay(dynamic q, dynamic answer) {
    if (answer == null) {
      return Text("No answer", style: GoogleFonts.outfit(color: Colors.grey, fontStyle: FontStyle.italic));
    }

    switch (q.type) {
      case 'media':
        final path = answer['local_path'];
        if (path == null) return const Text("File missing");
        return ClipRRect(
          borderRadius: BorderRadius.circular(8),
          child: Image.file(File(path), height: 80, width: 80, fit: BoxFit.cover),
        );
      case 'matrix':
        final list = answer as List;
        return Column(
          children: list.map((a) => Padding(
            padding: const EdgeInsets.symmetric(vertical: 2),
            child: Row(
              children: [
                Text(a['row_id'].toString(), style: const TextStyle(fontSize: 12, color: Colors.grey)),
                const Text(": ", style: TextStyle(color: Colors.grey)),
                Text(a['option_id'].toString(), style: const TextStyle(fontSize: 12, fontWeight: FontWeight.bold)),
              ],
            ),
          )).toList(),
        );
      case 'signature':
        return const Text("Signature present"); // Already in metadata card generally
      default:
        return Text(
          answer.toString(),
          style: GoogleFonts.outfit(
            fontWeight: FontWeight.w600,
            color: const Color(0xFF6750A4),
          ),
        );
    }
  }

  Widget _buildBottomBar(BuildContext context, ReviewProvider provider, dynamic survey, dynamic draft, Map<String, String> errors) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.05), blurRadius: 10, offset: const Offset(0, -5))],
      ),
      child: SafeArea(
        child: Row(
          children: [
            Expanded(
              child: OutlinedButton(
                onPressed: () => Navigator.pop(context),
                style: OutlinedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                ),
                child: const Text("Edit Answers"),
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: ElevatedButton(
                onPressed: provider.isLoading
                    ? null
                    : () async {
                        if (errors.isNotEmpty) {
                          ScaffoldMessenger.of(context).showSnackBar(
                            const SnackBar(content: Text("Please fix validation errors before submitting.")),
                          );
                          return;
                        }

                        final success = await provider.submitSurvey(survey, draft);
                        if (success && context.mounted) {
                          Navigator.pushNamedAndRemoveUntil(context, '/dashboard', (route) => false);
                        }
                      },
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFF6750A4),
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                ),
                child: provider.isLoading
                    ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                    : const Text("Final Submit"),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
