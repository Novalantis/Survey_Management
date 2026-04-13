import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../providers/survey_execution_provider.dart';
import 'widgets/question_factory.dart';

class SurveyPlayerScreen extends StatefulWidget {
  const SurveyPlayerScreen({super.key});

  @override
  State<SurveyPlayerScreen> createState() => _SurveyPlayerScreenState();
}

class _SurveyPlayerScreenState extends State<SurveyPlayerScreen> {
  bool _initialized = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (!_initialized) {
      final args = ModalRoute.of(context)!.settings.arguments;
      if (args is String) {
        context.read<SurveyExecutionProvider>().startSurvey(args);
      } else if (args is Map<String, dynamic>) {
        context.read<SurveyExecutionProvider>().startSurvey(
          args['surveyId'],
          initialIndex: args['initialIndex'] ?? 0,
        );
      }
      _initialized = true;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      appBar: _buildAppBar(context),
      body: Consumer<SurveyExecutionProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading && provider.currentSurvey == null) {
            return const Center(child: CircularProgressIndicator());
          }

          if (provider.currentSurvey == null) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.error_outline, size: 48, color: Colors.red),
                    const SizedBox(height: 16),
                    Text(
                      provider.error ?? "Failed to load survey",
                      textAlign: TextAlign.center,
                      style: GoogleFonts.outfit(color: Colors.red),
                    ),
                    const SizedBox(height: 24),
                    ElevatedButton(
                      onPressed: () => Navigator.pop(context),
                      child: const Text("Go Back"),
                    ),
                  ],
                ),
              ),
            );
          }

          final questions = provider.currentSurvey!.questions;
          final currentQuestion = questions[provider.currentIndex];
          final progress = (provider.currentIndex + 1) / questions.length;

          return Column(
            children: [
              _buildProgressBar(progress),
              if (provider.error != null) _buildErrorBanner(provider.error!),
              Expanded(
                child: AnimatedSwitcher(
                  duration: const Duration(milliseconds: 300),
                  transitionBuilder: (Widget child, Animation<double> animation) {
                    return FadeTransition(
                      opacity: animation,
                      child: SlideTransition(
                        position: Tween<Offset>(
                          begin: const Offset(0.2, 0),
                          end: Offset.zero,
                        ).animate(animation),
                        child: child,
                      ),
                    );
                  },
                  child: SingleChildScrollView(
                    key: ValueKey(provider.currentIndex),
                    child: QuestionFactory(
                      question: currentQuestion,
                      initialValue: provider.draft?.answers[currentQuestion.id],
                      onChanged: (value) => provider.updateAnswer(currentQuestion.id, value),
                    ),
                  ),
                ),
              ),
              _buildFooter(context, provider),
            ],
          );
        },
      ),
    );
  }

  PreferredSizeWidget _buildAppBar(BuildContext context) {
    final provider = context.watch<SurveyExecutionProvider>();
    return AppBar(
      backgroundColor: Colors.white,
      elevation: 0,
      leading: IconButton(
        icon: const Icon(Icons.close, color: Colors.black),
        onPressed: () => Navigator.pop(context),
      ),
      title: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            provider.currentSurvey?.title ?? "Survey",
            style: GoogleFonts.outfit(
              color: Colors.black,
              fontSize: 18,
              fontWeight: FontWeight.w600,
            ),
          ),
          if (provider.currentSurvey != null)
            Text(
              "Question ${provider.currentIndex + 1} of ${provider.currentSurvey!.questions.length}",
              style: GoogleFonts.outfit(
                color: Colors.grey,
                fontSize: 12,
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildProgressBar(double progress) {
    return Container(
      width: double.infinity,
      height: 4,
      color: const Color(0xFFF1F4F9),
      child: FractionallySizedBox(
        alignment: Alignment.centerLeft,
        widthFactor: progress,
        child: Container(
          decoration: const BoxDecoration(
            color: Color(0xFF6750A4),
            borderRadius: BorderRadius.only(
              topRight: Radius.circular(2),
              bottomRight: Radius.circular(2),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildErrorBanner(String error) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      color: Colors.red.shade50,
      child: Text(
        error,
        style: GoogleFonts.outfit(color: Colors.red, fontSize: 13),
      ),
    );
  }

  Widget _buildFooter(BuildContext context, SurveyExecutionProvider provider) {
    final isLast = provider.currentIndex == (provider.currentSurvey?.questions.length ?? 1) - 1;

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, -5),
          ),
        ],
      ),
      child: SafeArea(
        child: Row(
          children: [
            if (provider.currentIndex > 0)
              Expanded(
                flex: 1,
                child: OutlinedButton(
                  onPressed: provider.isLoading ? null : provider.previous,
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    side: const BorderSide(color: Color(0xFFE1E2E9)),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  child: Text(
                    "Previous",
                    style: GoogleFonts.outfit(
                      color: const Color(0xFF1A1C1E),
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                ),
              ),
            if (provider.currentIndex > 0) const SizedBox(width: 16),
            Expanded(
              flex: 2,
              child: ElevatedButton(
                onPressed: () {
                        if (isLast) {
                          Navigator.pushNamed(context, '/review');
                        } else {
                          provider.next();
                        }
                      },
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFF6750A4),
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
                child: provider.isLoading
                    ? const SizedBox(
                        height: 20,
                        width: 20,
                        child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                      )
                    : Text(
                        isLast ? "Review & Submit" : "Next Question",
                        style: GoogleFonts.outfit(
                          fontWeight: FontWeight.w600,
                        ),
                      ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
