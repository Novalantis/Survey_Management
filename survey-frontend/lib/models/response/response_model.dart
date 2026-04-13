import 'package:hive/hive.dart';

part 'response_model.g.dart';

@HiveType(typeId: 5)
class ResponseModel extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String surveyId;

  @HiveField(2)
  final String surveyTitle;

  @HiveField(3)
  final String status; // submitted, approved, rejected

  @HiveField(4)
  final String surveyVersion;

  @HiveField(5)
  final DateTime submittedAt;

  @HiveField(6)
  final double? latitude;

  @HiveField(7)
  final double? longitude;

  @HiveField(8)
  final DateTime? locationCapturedAt;

  @HiveField(9)
  final String? digitalSignatureUrl;

  @HiveField(10)
  final List<ResponseAnswerModel> answers;

  @HiveField(11)
  final String syncId;

  ResponseModel({
    required this.id,
    required this.surveyId,
    required this.surveyTitle,
    required this.status,
    required this.surveyVersion,
    required this.submittedAt,
    this.latitude,
    this.longitude,
    this.locationCapturedAt,
    this.digitalSignatureUrl,
    required this.answers,
    required this.syncId,
  });

  factory ResponseModel.fromJson(Map<String, dynamic> json) {
    return ResponseModel(
      id: json['id'],
      surveyId: json['survey_id'],
      surveyTitle: json['survey_title'] ?? 'Unknown Survey',
      status: json['status'],
      surveyVersion: json['survey_version'].toString(),
      submittedAt: DateTime.parse(json['created_at']),
      latitude: json['latitude'] != null ? double.tryParse(json['latitude'].toString()) : null,
      longitude: json['longitude'] != null ? double.tryParse(json['longitude'].toString()) : null,
      locationCapturedAt: json['captured_at'] != null ? DateTime.parse(json['captured_at']) : null,
      digitalSignatureUrl: json['digital_signature_url'],
      syncId: json['sync_id'] ?? '',
      answers: (json['answers'] as List? ?? [])
          .map((a) => ResponseAnswerModel.fromJson(a))
          .toList(),
    );
  }
}

@HiveType(typeId: 6)
class ResponseAnswerModel {
  @HiveField(0)
  final String questionId;

  @HiveField(1)
  final String? answerText;

  @HiveField(2)
  final double? answerNumeric;

  @HiveField(3)
  final String? answerFileUrl;

  @HiveField(4)
  final List<String>? options;

  @HiveField(5)
  final Map<String, dynamic>? answerJson;

  ResponseAnswerModel({
    required this.questionId,
    this.answerText,
    this.answerNumeric,
    this.answerFileUrl,
    this.options,
    this.answerJson,
  });

  factory ResponseAnswerModel.fromJson(Map<String, dynamic> json) {
    return ResponseAnswerModel(
      questionId: json['question_id'],
      answerText: json['answer_text'],
      answerNumeric: json['answer_numeric'] != null ? double.tryParse(json['answer_numeric'].toString()) : null,
      answerFileUrl: json['answer_file_url'],
      options: (json['options'] as List?)?.map((o) => o.toString()).toList(),
      answerJson: json['answer_json'],
    );
  }
}
