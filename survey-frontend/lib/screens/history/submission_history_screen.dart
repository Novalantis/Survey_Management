import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../providers/history_provider.dart';
import '../../widgets/submission_card.dart';
import 'submission_detail_screen.dart';

class SubmissionHistoryScreen extends StatefulWidget {
  const SubmissionHistoryScreen({super.key});

  @override
  State<SubmissionHistoryScreen> createState() => _SubmissionHistoryScreenState();
}

class _SubmissionHistoryScreenState extends State<SubmissionHistoryScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<HistoryProvider>().fetchSubmissions();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8F9FA),
      appBar: AppBar(
        title: Text(
          'Submission History',
          style: GoogleFonts.outfit(fontWeight: FontWeight.w600),
        ),
        backgroundColor: Colors.white,
        foregroundColor: Colors.black,
        elevation: 0,
        centerTitle: true,
      ),
      body: Consumer<HistoryProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading && provider.submissions.isEmpty) {
            return const Center(child: CircularProgressIndicator());
          }

          if (provider.error != null && provider.submissions.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                   const Icon(Icons.history_toggle_off, size: 64, color: Colors.grey),
                   const SizedBox(height: 16),
                   Text(
                    'Failed to load history',
                    style: GoogleFonts.outfit(fontSize: 16, color: Colors.grey.shade700),
                  ),
                   const SizedBox(height: 8),
                   ElevatedButton(
                    onPressed: () => provider.fetchSubmissions(),
                    child: const Text('Retry'),
                  ),
                ],
              ),
            );
          }

          if (provider.submissions.isEmpty) {
            return RefreshIndicator(
              onRefresh: () => provider.fetchSubmissions(),
              child: ListView(
                children: [
                  SizedBox(height: MediaQuery.of(context).size.height * 0.3),
                  Center(
                    child: Column(
                      children: [
                        const Icon(Icons.assignment_turned_in_outlined, size: 64, color: Colors.grey),
                        const SizedBox(height: 16),
                        Text(
                          'No submissions yet.',
                          style: GoogleFonts.outfit(color: Colors.grey),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            );
          }

          return RefreshIndicator(
            onRefresh: () => provider.fetchSubmissions(),
            child: ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: provider.submissions.length,
              itemBuilder: (context, index) {
                final sub = provider.submissions[index];
                return SubmissionCard(
                  submission: sub,
                  onTap: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => SubmissionDetailScreen(submission: sub),
                      ),
                    );
                  },
                );
              },
            ),
          );
        },
      ),
    );
  }
}
