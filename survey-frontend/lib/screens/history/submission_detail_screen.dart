import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';
import '../../models/response/response_model.dart';
import '../../models/response/approval_history_model.dart';
import '../../providers/history_provider.dart';

class SubmissionDetailScreen extends StatefulWidget {
  final ResponseModel submission;

  const SubmissionDetailScreen({super.key, required this.submission});

  @override
  State<SubmissionDetailScreen> createState() => _SubmissionDetailScreenState();
}

class _SubmissionDetailScreenState extends State<SubmissionDetailScreen> {
  List<ApprovalHistoryModel>? _approvalHistory;
  bool _loadingHistory = false;

  @override
  void initState() {
    super.initState();
    if (widget.submission.status == 'rejected') {
      _loadHistory();
    }
  }

  Future<void> _loadHistory() async {
    setState(() => _loadingHistory = true);
    final history = await context.read<HistoryProvider>().fetchApprovalHistory(widget.submission.id);
    if (mounted) {
      setState(() {
        _approvalHistory = history;
        _loadingHistory = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      appBar: AppBar(
        title: Text('Submission Details', style: GoogleFonts.outfit(fontWeight: FontWeight.w600)),
        backgroundColor: Colors.white,
        foregroundColor: Colors.black,
        elevation: 0,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _buildHeader(),
            const Divider(height: 40),
            if (widget.submission.status == 'rejected') ...[
              _buildRejectionSection(),
              const Divider(height: 40),
            ],
            Text(
              'Answers',
              style: GoogleFonts.outfit(fontSize: 18, fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 16),
            ...widget.submission.answers.map((a) => _buildAnswerTile(a)),
            const SizedBox(height: 100), // Space for FAB
          ],
        ),
      ),
      bottomNavigationBar: widget.submission.status == 'rejected' ? _buildCorrectionBar() : null,
    );
  }

  Widget _buildHeader() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          widget.submission.surveyTitle,
          style: GoogleFonts.outfit(fontSize: 22, fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 8),
        Text(
          'Submitted on ${DateFormat('MMMM dd, yyyy • hh:mm a').format(widget.submission.submittedAt)}',
          style: GoogleFonts.outfit(color: Colors.grey.shade600),
        ),
        const SizedBox(height: 12),
        _StatusBadge(status: widget.submission.status, isLarge: true),
      ],
    );
  }

  Widget _buildRejectionSection() {
    if (_loadingHistory) return const Center(child: LinearProgressIndicator());
    if (_approvalHistory == null || _approvalHistory!.isEmpty) return const SizedBox();

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.red.shade50,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.red.shade200),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.feedback_outlined, color: Colors.red.shade700, size: 20),
              const SizedBox(width: 8),
              Text(
                'Reviewer Feedback',
                style: GoogleFonts.outfit(
                  fontWeight: FontWeight.w700,
                  color: Colors.red.shade700,
                  fontSize: 16,
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          ..._approvalHistory!.map((h) => Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${h.reviewerName}:',
                  style: GoogleFonts.outfit(fontWeight: FontWeight.w600, fontSize: 13),
                ),
                Text(
                  h.comment,
                  style: GoogleFonts.outfit(color: Colors.red.shade900),
                ),
                if (h.reason != null)
                  Text(
                    'Reason: ${h.reason}',
                    style: GoogleFonts.outfit(fontSize: 12, fontStyle: FontStyle.italic),
                  ),
              ],
            ),
          )),
        ],
      ),
    );
  }

  Widget _buildAnswerTile(ResponseAnswerModel answer) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Q: ${answer.questionId}', // In a real app we'd map ID to Title
            style: GoogleFonts.outfit(fontSize: 14, fontWeight: FontWeight.w600, color: Colors.grey.shade600),
          ),
          const SizedBox(height: 4),
          if (answer.answerFileUrl != null)
            _buildMediaPreview(answer.answerFileUrl!)
          else if (answer.answerJson != null)
             Text(answer.answerJson.toString(), style: GoogleFonts.outfit(fontSize: 16))
          else if (answer.options != null)
             Wrap(
               spacing: 8,
               children: answer.options!.map((o) => Chip(label: Text(o, style: const TextStyle(fontSize: 12)))).toList(),
             )
          else
            Text(
              answer.answerText ?? answer.answerNumeric?.toString() ?? 'No answer',
              style: GoogleFonts.outfit(fontSize: 16, color: const Color(0xFF1A1C1E)),
            ),
        ],
      ),
    );
  }

  Widget _buildMediaPreview(String url) {
    return Container(
      height: 120,
      width: 120,
      margin: const EdgeInsets.only(top: 8),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(12),
        image: DecorationImage(
          image: NetworkImage(url),
          fit: BoxFit.cover,
        ),
      ),
    );
  }

  Widget _buildCorrectionBar() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.05), blurRadius: 10, offset: const Offset(0, -5))],
      ),
      child: SafeArea(
        child: ElevatedButton(
          onPressed: () async {
            final initialIndex = await context.read<HistoryProvider>().prepareCorrection(
              widget.submission,
              _approvalHistory ?? [],
            );
            
            if (mounted) {
              Navigator.pushNamed(
                context, 
                '/survey_player',
                arguments: {
                  'surveyId': widget.submission.surveyId,
                  'initialIndex': initialIndex,
                },
              );
            }
          },
          style: ElevatedButton.styleFrom(
            backgroundColor: const Color(0xFF6750A4),
            padding: const EdgeInsets.symmetric(vertical: 16),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          ),
          child: Text(
            'Correct & Resubmit',
            style: GoogleFonts.outfit(fontWeight: FontWeight.w600, color: Colors.white),
          ),
        ),
      ),
    );
  }
}

class _StatusBadge extends StatelessWidget {
  final String status;
  final bool isLarge;

  const _StatusBadge({required this.status, this.isLarge = false});

  @override
  Widget build(BuildContext context) {
    Color color;
    Color bgColor;

    switch (status.toLowerCase()) {
      case 'approved':
        color = Colors.green.shade700;
        bgColor = Colors.green.shade50;
        break;
      case 'rejected':
        color = Colors.red.shade700;
        bgColor = Colors.red.shade50;
        break;
      case 'submitted':
        color = Colors.blue.shade700;
        bgColor = Colors.blue.shade50;
        break;
      default:
        color = Colors.orange.shade700;
        bgColor = Colors.orange.shade50;
    }

    return Container(
      padding: EdgeInsets.symmetric(horizontal: isLarge ? 12 : 8, vertical: isLarge ? 6 : 4),
      decoration: BoxDecoration(
        color: bgColor,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Text(
        status.toUpperCase(),
        style: GoogleFonts.outfit(
          fontSize: isLarge ? 12 : 10,
          fontWeight: FontWeight.w700,
          color: color,
        ),
      ),
    );
  }
}
