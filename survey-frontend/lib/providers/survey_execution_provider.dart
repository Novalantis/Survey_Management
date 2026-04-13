import 'dart:io';
import 'package:flutter/material.dart';
import '../models/survey/survey_detail_model.dart';
import '../models/response/draft_response_model.dart';
import '../services/survey_service.dart';
import '../services/response_service.dart';
import '../services/media_service.dart';
import '../local_db/local_storage.dart';

class SurveyExecutionProvider with ChangeNotifier {
  final SurveyService _surveyService;
  final ResponseService _responseService;
  final MediaService _mediaService;

  SurveyDetailModel? _currentSurvey;
  DraftResponse? _draft;
  int _currentIndex = 0;
  bool _isLoading = false;
  String? _error;

  SurveyExecutionProvider(
    this._surveyService,
    this._responseService,
    this._mediaService,
  );

  SurveyDetailModel? get currentSurvey => _currentSurvey;
  DraftResponse? get draft => _draft;
  int get currentIndex => _currentIndex;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> startSurvey(String surveyId, {int initialIndex = 0}) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      // 1. Try to load cached survey detail
      _currentSurvey = LocalStorage.surveyDetailsBox.get(surveyId);

      // 2. Fetch fresh from API if online
      try {
        final freshSurvey = await _surveyService.fetchSurveyDetail(surveyId);
        _currentSurvey = freshSurvey;
        await LocalStorage.surveyDetailsBox.put(surveyId, freshSurvey);
      } catch (e) {
        if (_currentSurvey == null) rethrow;
        // If offline and have cache, continue with cache
      }

      // 3. Load existing draft or create new one
      _draft = LocalStorage.draftResponsesBox.get(surveyId);
      if (_draft == null) {
        _draft = DraftResponse.newDraft(surveyId, _currentSurvey!.version.toString());
        await saveDraft();
      }

      _currentIndex = initialIndex;
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _isLoading = false;
      _error = e.toString();
      notifyListeners();
    }
  }

  void updateAnswer(String questionId, dynamic value) {
    if (_draft == null) return;
    _draft!.answers[questionId] = value;
    _draft!.updatedAt = DateTime.now();
    notifyListeners();
    saveDraft();
  }

  void updateGeoLocation(double lat, double lng, DateTime capturedAt) {
    if (_draft == null) return;
    _draft!.latitude = lat;
    _draft!.longitude = lng;
    _draft!.locationCapturedAt = capturedAt;
    _draft!.updatedAt = DateTime.now();
    notifyListeners();
    saveDraft();
  }

  void updateSignature(String localPath) {
    if (_draft == null) return;
    _draft!.digitalSignatureUrl = localPath; // Store local path temporarily
    _draft!.updatedAt = DateTime.now();
    notifyListeners();
    saveDraft();
  }

  Future<void> saveDraft() async {
    if (_draft == null) return;
    await LocalStorage.draftResponsesBox.put(_draft!.surveyId, _draft!);
  }

  void next() {
    if (_currentSurvey == null || _currentIndex >= _currentSurvey!.questions.length - 1) return;
    
    // Matrix validation: if required == true, each row must have a value
    final currentQuestion = _currentSurvey!.questions[_currentIndex];
    if (currentQuestion.type == 'matrix' && currentQuestion.required) {
      final rows = (currentQuestion.metadata?['rows'] as List?) ?? [];
      final answer = _draft?.answers[currentQuestion.id] as List? ?? [];
      if (answer.length < rows.length) {
        // Validation failed - in a real app we'd show a toast or alert
        _error = "Please answer all rows in this question.";
        notifyListeners();
        return;
      }
    }

    _currentIndex++;
    _error = null;
    notifyListeners();
  }

  void previous() {
    if (_currentIndex <= 0) return;
    _currentIndex--;
    _error = null;
    notifyListeners();
  }
  void goToIndex(int index) {
    if (_currentSurvey == null || index < 0 || index >= _currentSurvey!.questions.length) return;
    _currentIndex = index;
    _error = null;
    notifyListeners();
  }

  Future<bool> submit() async {
    if (_draft == null || _currentSurvey == null) return false;
    
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      // 1. Digital Signature Upload
      String? finalSignatureUrl = _draft!.digitalSignatureUrl;
      if (finalSignatureUrl != null && !finalSignatureUrl.startsWith('http')) {
        finalSignatureUrl = await _mediaService.uploadMedia(File(finalSignatureUrl));
      }

      // 2. Media Upload Phase (for answers)
      final answers = Map<String, dynamic>.from(_draft!.answers);
      for (var entry in answers.entries) {
        final answerData = entry.value;
        if (answerData is Map && answerData.containsKey('local_path')) {
          final fileUrl = await _mediaService.uploadMedia(File(answerData['local_path']));
          answers[entry.key] = {
            ...answerData,
            'answer_file_url': fileUrl,
          };
        }
      }

      // 3. Final Submission Phase
      final responsePayload = {
        'survey_id': _draft!.surveyId,
        'sync_id': _draft!.syncId,
        'latitude': _draft!.latitude,
        'longitude': _draft!.longitude,
        'captured_at': _draft!.locationCapturedAt?.toIso8601String(),
        'digital_signature_url': finalSignatureUrl,
        'answers': answers.entries.map((e) {
          final question = _currentSurvey!.questions.firstWhere((q) => q.id == e.key);
          return {
            'question_id': e.key,
            'answer_text': (question.type == 'text' || question.type == 'textarea') ? e.value.toString() : null,
            'answer_numeric': (question.type == 'text' && double.tryParse(e.value.toString()) != null) 
                ? double.tryParse(e.value.toString()) 
                : null,
            'answer_file_url': (e.value is Map) ? e.value['answer_file_url'] : null,
            'options': (e.value is List) ? e.value : null,
            'location_data': (e.value is Map && e.value.containsKey('latitude')) ? e.value : null,
          };
        }).toList(),
      };

      final success = await _responseService.submitResponse(responsePayload);
      if (success) {
        await LocalStorage.draftResponsesBox.delete(_draft!.surveyId);
        _draft = null;
      }

      _isLoading = false;
      notifyListeners();
      return success;
    } catch (e) {
      _isLoading = false;
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }
}
