import 'package:flutter/material.dart';
import '../services/sync_service.dart';
import './sync_provider.dart';
import '../models/survey/survey_detail_model.dart';
import '../models/response/draft_response_model.dart';

class ReviewProvider with ChangeNotifier {
  final SyncService _syncService;
  final SyncProvider _syncProvider;

  bool _isLoading = false;
  String? _error;

  ReviewProvider(this._syncService, this._syncProvider);

  bool get isLoading => _isLoading;
  String? get error => _error;

  Map<String, String> validate(SurveyDetailModel survey, DraftResponse draft) {
    Map<String, String> errors = {};

    for (var question in survey.questions) {
      final answer = draft.answers[question.id];

      // 1. Required question validation
      if (question.required && (answer == null || answer.toString().isEmpty)) {
        errors[question.id] = "This question is required.";
      }

      // 2. Matrix validation
      if (question.type == 'matrix' && question.required) {
        final rows = (question.metadata?['rows'] as List?) ?? [];
        final matrixAnswer = answer as List? ?? [];
        if (matrixAnswer.length < rows.length) {
          errors[question.id] = "Please answer all rows.";
        }
      }

      // 3. Media validation (if required handled by required flag above mostly)
      if (question.type == 'media' && question.required && answer == null) {
        errors[question.id] = "Please upload the required media.";
      }
    }

    // 4. Geo validation
    bool hasGeoAuto = survey.questions.any((q) => q.type == 'geo_auto');
    if (hasGeoAuto && (draft.latitude == null || draft.longitude == null)) {
      errors['geo'] = "GPS coordinates are required but were not captured.";
    }

    // 5. Signature validation
    bool hasSignature = survey.questions.any((q) => q.type == 'signature');
    if (hasSignature && (draft.digitalSignatureUrl == null)) {
      errors['signature'] = "Digital signature is required.";
    }

    return errors;
  }

  Future<bool> submitSurvey(SurveyDetailModel survey, DraftResponse draft) async {
    if (_syncProvider.isSyncing(draft.surveyId)) {
      _error = "Background sync is currently processing this survey. Please wait.";
      notifyListeners();
      return false;
    }

    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final success = await _syncService.syncDraft(draft);
      if (success) {
        _isLoading = false;
        notifyListeners();
        return true;
      } else {
        throw Exception("Submission failed. It will be retried automatically when online.");
      }
    } catch (e) {
      _error = e.toString();
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }
}
