import 'package:flutter/material.dart';
import '../models/response/response_model.dart';
import '../models/response/approval_history_model.dart';
import '../models/response/draft_response_model.dart';
import '../services/api_client.dart';
import '../local_db/local_storage.dart';

class HistoryProvider with ChangeNotifier {
  final ApiClient _apiClient;

  List<ResponseModel> _submissions = [];
  bool _isLoading = false;
  String? _error;

  HistoryProvider(this._apiClient);

  List<ResponseModel> get submissions => _submissions;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> fetchSubmissions() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      // 1. Load from Cache first
      final cached = LocalStorage.responsesBox.values.cast<ResponseModel>().toList();
      if (cached.isNotEmpty) {
        _submissions = cached;
        notifyListeners();
      }

      // 2. Fetch fresh
      final response = await _apiClient.dio.get('/api/v1/responses');
      if (response.data['success']) {
        final List data = response.data['data'];
        _submissions = data.map((json) => ResponseModel.fromJson(json)).toList();
        
        // Update Cache
        await LocalStorage.responsesBox.clear();
        for (var sub in _submissions) {
          await LocalStorage.responsesBox.put(sub.id, sub);
        }
      }
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _isLoading = false;
      _error = e.toString();
      notifyListeners();
    }
  }

  Future<List<ApprovalHistoryModel>> fetchApprovalHistory(String responseId) async {
    try {
      final response = await _apiClient.dio.get('/api/v1/approvals/$responseId/history');
      if (response.data['success']) {
        final List data = response.data['data'];
        return data.map((json) => ApprovalHistoryModel.fromJson(json)).toList();
      }
    } catch (e) {
      debugPrint("Error fetching approval history: $e");
    }
    return [];
  }

  Future<int> prepareCorrection(ResponseModel response, List<ApprovalHistoryModel> history) async {
    // 1. Check if draft already exists
    var draft = LocalStorage.draftResponsesBox.get(response.surveyId);
    
    if (draft == null || draft.status != 'rejected') {
      // 2. Reconstruct DraftResponse
      final answers = <String, dynamic>{};
      for (var answer in response.answers) {
        if (answer.answerFileUrl != null) {
          answers[answer.questionId] = {
            'answer_file_url': answer.answerFileUrl,
            'local_path': null, // We reuse the remote URL
          };
        } else if (answer.answerJson != null) {
          answers[answer.questionId] = answer.answerJson;
        } else if (answer.options != null) {
          answers[answer.questionId] = answer.options;
        } else if (answer.answerNumeric != null) {
          answers[answer.questionId] = answer.answerNumeric;
        } else {
          answers[answer.questionId] = answer.answerText;
        }
      }

      draft = DraftResponse(
        surveyId: response.surveyId,
        syncId: response.syncId, // Refinement 1: Reuse original sync_id
        answers: answers,
        status: 'rejected',
        createdAt: response.submittedAt,
        updatedAt: DateTime.now(),
        latitude: response.latitude,
        longitude: response.longitude,
        locationCapturedAt: response.locationCapturedAt,
        digitalSignatureUrl: response.digitalSignatureUrl,
        surveyVersion: response.surveyVersion,
        reviewerComments: history.map((h) => {
          'reviewer_name': h.reviewerName,
          'comment': h.comment,
          'reason': h.reason,
          'created_at': h.createdAt.toIso8601String(),
          'question_id': h.questionId,
        }).toList(), // Refinement 2: Persist comments
      );

      await LocalStorage.draftResponsesBox.put(response.surveyId, draft);
    }

    // 3. Find first rejected question index (Refinement 3)
    int initialIndex = 0;
    final survey = LocalStorage.surveyDetailsBox.get(response.surveyId);
    if (survey != null) {
      // Search history for question-specific comments
      final commentedQuestionId = history.firstWhere(
        (h) => h.questionId != null, 
        orElse: () => ApprovalHistoryModel(reviewerName: '', comment: '', createdAt: DateTime.now())
      ).questionId;

      if (commentedQuestionId != null) {
        final idx = survey.questions.indexWhere((q) => q.id == commentedQuestionId);
        if (idx != -1) initialIndex = idx;
      }
    }

    return initialIndex;
  }
}
