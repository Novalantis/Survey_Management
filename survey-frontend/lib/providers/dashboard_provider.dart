import 'package:flutter/material.dart';
import 'survey_provider.dart';
import 'history_provider.dart';
import 'sync_provider.dart';
import '../local_db/local_storage.dart';

class DashboardProvider with ChangeNotifier {
  final SurveyProvider surveyProvider;
  final HistoryProvider historyProvider;
  final SyncProvider syncProvider;

  DateTime? _lastUpdated;

  DashboardProvider({
    required this.surveyProvider,
    required this.historyProvider,
    required this.syncProvider,
  }) {
    _lastUpdated = DateTime.now();
    // Listen to changes in source providers to refresh metrics
    surveyProvider.addListener(_onDependencyChanged);
    historyProvider.addListener(_onDependencyChanged);
    syncProvider.addListener(_onDependencyChanged);
  }

  void _onDependencyChanged() {
    _lastUpdated = DateTime.now();
    notifyListeners();
  }

  DateTime? get lastUpdated => _lastUpdated;

  int get totalActive => surveyProvider.surveys.where((s) => s.status == 'active').length;

  int get completedCount {
    return surveyProvider.surveys.where((s) {
      final status = s.latestResponseStatus?.toLowerCase();
      // Refinement 1: Approved OR (Submitted AND Synced)
      if (status == 'approved') return true;
      if (status == 'submitted') {
        final isPendingSync = LocalStorage.draftResponsesBox.values.any(
          (d) => d.surveyId == s.id && d.syncStatus == 'pending'
        );
        return !isPendingSync;
      }
      return false;
    }).length;
  }

  int get rejectedCount {
    // Refinement 2: Unresolved rejected surveys (no local correction draft exists)
    return surveyProvider.surveys.where((s) {
      if (s.latestResponseStatus?.toLowerCase() != 'rejected') return false;
      // If a draft exists, it's being corrected
      final hasDraft = LocalStorage.draftResponsesBox.get(s.id) != null;
      return !hasDraft;
    }).length;
  }

  int get pendingSyncCount => syncProvider.pendingCount;

  int get draftsCount {
    // Local drafts that are NOT pending sync
    return LocalStorage.draftResponsesBox.values
        .where((d) => d.syncStatus != 'pending')
        .length;
  }

  double get completionRate {
    // Refinement 3: Denominator = active surveys only
    final activeCount = totalActive;
    if (activeCount == 0) return 0.0;
    return (completedCount / activeCount) * 100;
  }

  Future<void> refreshAll() async {
    await Future.wait([
      surveyProvider.refreshSurveys(),
      historyProvider.fetchSubmissions(),
      syncProvider.syncAllPending(),
    ]);
    _lastUpdated = DateTime.now();
    notifyListeners();
  }

  @override
  void dispose() {
    surveyProvider.removeListener(_onDependencyChanged);
    historyProvider.removeListener(_onDependencyChanged);
    syncProvider.removeListener(_onDependencyChanged);
    super.dispose();
  }
}
