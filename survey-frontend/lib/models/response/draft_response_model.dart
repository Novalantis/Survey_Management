import 'package:hive/hive.dart';
import 'package:uuid/uuid.dart';

part 'draft_response_model.g.dart';

@HiveType(typeId: 4)
class DraftResponse extends HiveObject {
  @HiveField(0)
  final String surveyId;

  @HiveField(1)
  final String syncId; // Unique UUID for offline sync

  @HiveField(2)
  final Map<String, dynamic> answers; // questionId -> answer_data

  @HiveField(3)
  String status; // draft, submitted, rejected

  @HiveField(4)
  final DateTime createdAt;

  @HiveField(5)
  DateTime updatedAt;

  @HiveField(6)
  double? latitude;

  @HiveField(7)
  double? longitude;

  @HiveField(8)
  DateTime? locationCapturedAt;

  @HiveField(9)
  String? digitalSignatureUrl;

  @HiveField(10)
  String syncStatus; // none, pending, synced

  @HiveField(11)
  final String surveyVersion;

  @HiveField(12)
  List<Map<String, dynamic>>? reviewerComments; // Persisted comments for rejection

  DraftResponse({
    required this.surveyId,
    required this.syncId,
    required this.answers,
    this.status = 'draft',
    required this.createdAt,
    required this.updatedAt,
    this.latitude,
    this.longitude,
    this.locationCapturedAt,
    this.digitalSignatureUrl,
    this.syncStatus = 'none',
    required this.surveyVersion,
    this.reviewerComments,
  });

  factory DraftResponse.newDraft(String surveyId, String version) {
    final now = DateTime.now();
    return DraftResponse(
      surveyId: surveyId,
      syncId: const Uuid().v4(),
      answers: {},
      createdAt: now,
      updatedAt: now,
      surveyVersion: version,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'survey_id': surveyId,
      'sync_id': syncId,
      'survey_version': surveyVersion,
      'latitude': latitude,
      'longitude': longitude,
      'captured_at': locationCapturedAt?.toIso8601String(),
      'digital_signature_url': digitalSignatureUrl,
      'status': status,
      'answers': answers.entries.map((e) => {
        'question_id': e.key,
        ... (e.value is Map ? e.value : {'answer_text': e.value.toString()})
      }).toList(),
    };
  }
}
