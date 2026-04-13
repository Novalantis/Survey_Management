import 'dart:async';
import 'package:flutter/material.dart';
import 'package:connectivity_plus/connectivity_plus.dart';
import '../models/survey/survey_model.dart';
import '../repositories/survey_repository.dart';
import '../services/response_service.dart';

class SurveyProvider with ChangeNotifier {
  final SurveyRepository _surveyRepository;
  final ResponseService _responseService;
  
  List<Survey> _surveys = [];
  bool _isLoading = false;
  String? _errorMessage;
  StreamSubscription? _connectivitySubscription;

  SurveyProvider(this._surveyRepository, this._responseService) {
    _initConnectivityListener();
  }

  List<Survey> get surveys => _surveys;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;

  void _initConnectivityListener() {
    _connectivitySubscription = Connectivity().onConnectivityChanged.listen((List<ConnectivityResult> results) {
      if (results.isNotEmpty && results.first != ConnectivityResult.none && _surveys.isEmpty) {
        refreshSurveys();
      }
    });
  }

  Future<void> fetchSurveys({bool refresh = false}) async {
    _isLoading = true;
    _errorMessage = null;
    if (!refresh) notifyListeners();

    try {
      // 1. Load surveys (Hive-first logic is inside the repository)
      final surveysResult = await _surveyRepository.getSurveys(refresh: refresh);
      _surveys = surveysResult;

      // 2. If online, fetch user responses to update statuses
      final results = await Connectivity().checkConnectivity();
      if (results.isNotEmpty && results.first != ConnectivityResult.none) {
        try {
          final responses = await _responseService.fetchMyResponses();
          _mapResponsesToSurveys(responses);
        } catch (e) {
          debugPrint('Failed to fetch response metadata: $e');
          // Non-critical: allow surveys to show even if response metadata fails
        }
      }
    } catch (e) {
      _errorMessage = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  void _mapResponsesToSurveys(List<Map<String, dynamic>> responses) {
    final responseMap = {for (var r in responses) r['survey_id']: r};

    for (var survey in _surveys) {
      final response = responseMap[survey.id];
      if (response != null) {
        survey.latestResponseStatus = response['status'];
        survey.latestResponseId = response['id'];
      }
    }
  }

  Future<void> refreshSurveys() async {
    await fetchSurveys(refresh: true);
  }

  @override
  void dispose() {
    _connectivitySubscription?.cancel();
    super.dispose();
  }
}
