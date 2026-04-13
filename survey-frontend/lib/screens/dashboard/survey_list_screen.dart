import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/survey_provider.dart';
import '../../widgets/survey_card.dart';
import '../../widgets/survey_card_shimmer.dart';
import '../../providers/sync_provider.dart';
import '../../providers/dashboard_provider.dart';
import '../../widgets/dashboard_progress_panel.dart';

class SurveyListScreen extends StatefulWidget {
  const SurveyListScreen({super.key});

  @override
  State<SurveyListScreen> createState() => _SurveyListScreenState();
}

class _SurveyListScreenState extends State<SurveyListScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<SurveyProvider>().fetchSurveys();
      _setupSyncListener();
    });
  }

  void _setupSyncListener() {
    final syncProvider = context.read<SyncProvider>();
    syncProvider.addListener(() {
      if (syncProvider.lastSyncStatus && mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Background synchronization complete!'),
            backgroundColor: Colors.green,
            behavior: SnackBarBehavior.floating,
          ),
        );
        // Refresh survey list to update badges/statuses
        context.read<SurveyProvider>().refreshSurveys();
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Available Surveys'),
        actions: [
          IconButton(
            icon: const Icon(Icons.history),
            onPressed: () => Navigator.pushNamed(context, '/history'),
          ),
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<SurveyProvider>().refreshSurveys(),
          ),
        ],
      ),
      body: Consumer<SurveyProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading && provider.surveys.isEmpty) {
            return ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: 5,
              itemBuilder: (context, index) => const SurveyCardShimmer(),
            );
          }

          if (provider.errorMessage != null && provider.surveys.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(Icons.error_outline, size: 48, color: Colors.red),
                  const SizedBox(height: 16),
                  Text(
                    'Failed to load surveys',
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                  const SizedBox(height: 8),
                  Text(provider.errorMessage!),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => provider.refreshSurveys(),
                    child: const Text('Try Again'),
                  ),
                ],
              ),
            );
          }

          if (provider.surveys.isEmpty) {
            return RefreshIndicator(
              onRefresh: () => context.read<DashboardProvider>().refreshAll(),
              child: ListView(
                children: [
                  const DashboardProgressPanel(),
                  SizedBox(height: MediaQuery.of(context).size.height * 0.2),
                  const Center(
                    child: Column(
                      children: [
                        Icon(Icons.assignment_outlined, size: 64, color: Colors.grey),
                        SizedBox(height: 16),
                        Text('No surveys available at the moment.'),
                      ],
                    ),
                  ),
                ],
              ),
            );
          }

          return RefreshIndicator(
            onRefresh: () => context.read<DashboardProvider>().refreshAll(),
            child: ListView(
              padding: const EdgeInsets.symmetric(vertical: 16),
              children: [
                const DashboardProgressPanel(),
                ...provider.surveys.map((survey) => Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  child: SurveyCard(survey: survey),
                )),
              ],
            ),
          );
        },
      ),
    );
  }
}
