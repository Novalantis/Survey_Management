import 'dart:io';
import 'package:flutter/foundation.dart';
import '../models/response/draft_response_model.dart';
import './response_service.dart';
import './media_service.dart';
import './auth_service.dart';
import '../local_db/local_storage.dart';

class SyncService {
  final ResponseService _responseService;
  final MediaService _mediaService;
  final AuthService _authService;

  SyncService(this._responseService, this._mediaService, this._authService);

  Future<bool> syncDraft(DraftResponse draft) async {
    try {
      // 1. JWT Refresh Check
      // We check if we can get a me() or just try to refresh
      final refreshSuccess = await _authService.refreshToken();
      if (!refreshSuccess) {
        debugPrint("Sync skipped: Unable to refresh token");
        return false;
      }

      // 2. Load survey detail for Mapping
      final survey = LocalStorage.surveyDetailsBox.get(draft.surveyId);
      if (survey == null) {
        debugPrint("Sync failed: Survey details not found for ${draft.surveyId}");
        return false;
      }

      // 3. Stage: Media Upload (with persistence)
      if (draft.digitalSignatureUrl != null && !draft.digitalSignatureUrl!.startsWith('http')) {
        final remoteUrl = await _mediaService.uploadMedia(File(draft.digitalSignatureUrl!));
        draft.digitalSignatureUrl = remoteUrl;
        await LocalStorage.draftResponsesBox.put(draft.surveyId, draft); // Persist URL
      }

      final Map<String, dynamic> answers = Map<String, dynamic>.from(draft.answers);
      bool mediaUpdated = false;
      for (var entry in answers.entries) {
        final val = entry.value;
        if (val is Map && val.containsKey('local_path') && val['answer_file_url'] == null) {
          final remoteUrl = await _mediaService.uploadMedia(File(val['local_path']));
          answers[entry.key] = {
            ...val,
            'answer_file_url': remoteUrl,
          };
          mediaUpdated = true;
        }
      }

      if (mediaUpdated) {
        draft.answers.addAll(answers);
        await LocalStorage.draftResponsesBox.put(draft.surveyId, draft); // Persist URLs
      }

      // 4. Stage: Response Post
      final payload = {
        'survey_id': draft.surveyId,
        'sync_id': draft.syncId,
        'survey_version': draft.surveyVersion,
        'latitude': draft.latitude,
        'longitude': draft.longitude,
        'captured_at': draft.locationCapturedAt?.toIso8601String(),
        'digital_signature_url': draft.digitalSignatureUrl,
        'status': 'submitted',
        'answers': answers.entries.map((e) {
          final question = survey.questions.firstWhere((q) => q.id == e.key);
          return {
            'question_id': e.key,
            'answer_text': (question.type == 'text' || question.type == 'textarea') ? e.value.toString() : null,
            'answer_numeric': (question.type == 'text' && double.tryParse(e.value.toString()) != null)
                ? double.tryParse(e.value.toString())
                : null,
            'answer_file_url': (e.value is Map) ? e.value['answer_file_url'] : null,
            'options': (e.value is List) ? e.value : null,
            'answer_json': (question.type == 'matrix') ? e.value : null,
          };
        }).toList(),
      };

      final success = await _responseService.submitResponse(payload);
      if (success) {
        await LocalStorage.draftResponsesBox.delete(draft.surveyId);
        return true;
      }
    } catch (e) {
      debugPrint("Sync error for ${draft.syncId}: $e");
    }
    return false;
  }

  Future<int> syncAllPending() async {
    final pendingDrafts = LocalStorage.draftResponsesBox.values
        .where((d) => d.syncStatus == 'pending')
        .toList();

    int successCount = 0;
    // Sequential processing (refinement 4)
    for (var draft in pendingDrafts) {
      final success = await syncDraft(draft);
      if (success) successCount++;
    }
    return successCount;
  }
}
