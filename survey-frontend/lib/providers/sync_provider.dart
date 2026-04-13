import 'dart:async';
import 'package:flutter/material.dart';
import 'package:connectivity_plus/connectivity_plus.dart';
import '../services/sync_service.dart';
import '../local_db/local_storage.dart';

class SyncProvider with ChangeNotifier {
  final SyncService _syncService;
  
  bool _isSyncing = false;
  DateTime? _lastSyncTime;
  int _pendingCount = 0;
  
  // Refinement 1: Locking mechanism
  final Set<String> _activeSyncJobs = {}; 

  StreamSubscription? _connectivitySubscription;
  Timer? _periodicTimer;

  SyncProvider(this._syncService) {
    _updatePendingCount();
    _initListeners();
    // Manual sync on startup
    syncAllPending();
  }

  bool get isSyncingGlobal => _isSyncing;
  bool isSyncing(String surveyId) => _activeSyncJobs.contains(surveyId);
  DateTime? get lastSyncTime => _lastSyncTime;
  int get pendingCount => _pendingCount;

  void _initListeners() {
    // 1. Connectivity Trigger
    _connectivitySubscription = Connectivity().onConnectivityChanged.listen((List<ConnectivityResult> results) {
      if (results.isNotEmpty && results.first != ConnectivityResult.none) {
        syncAllPending();
      }
    });

    // 2. Periodic Trigger (5 mins)
    _periodicTimer = Timer.periodic(const Duration(minutes: 5), (_) {
      syncAllPending();
    });
  }

  void _updatePendingCount() {
    _pendingCount = LocalStorage.draftResponsesBox.values
        .where((d) => d.syncStatus == 'pending')
        .length;
    notifyListeners();
  }

  Future<void> syncAllPending() async {
    if (_isSyncing) return;
    
    final pendingDrafts = LocalStorage.draftResponsesBox.values
        .where((d) => d.syncStatus == 'pending' && !_activeSyncJobs.contains(d.surveyId))
        .toList();

    if (pendingDrafts.isEmpty) return;

    _isSyncing = true;
    notifyListeners();

    int successTotal = 0;
    for (var draft in pendingDrafts) {
      _activeSyncJobs.add(draft.surveyId);
      notifyListeners();

      final success = await _syncService.syncDraft(draft);
      if (success) successTotal++;

      _activeSyncJobs.remove(draft.surveyId);
      _updatePendingCount();
    }

    _isSyncing = false;
    _lastSyncTime = DateTime.now();
    notifyListeners();

    if (successTotal > 0) {
      // Trigger notification in UI (could use a dedicated stream if needed)
      _lastSyncStatus = true;
      notifyListeners();
      // Reset after a delay so the UI can clear the snackbar logic
      Future.delayed(const Duration(seconds: 1), () {
        _lastSyncStatus = false;
        notifyListeners();
      });
    }
  }

  bool _lastSyncStatus = false;
  bool get lastSyncStatus => _lastSyncStatus;

  @override
  void dispose() {
    _connectivitySubscription?.cancel();
    _periodicTimer?.cancel();
    super.dispose();
  }
}
