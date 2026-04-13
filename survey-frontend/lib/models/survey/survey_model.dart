import 'package:hive/hive.dart';

part 'survey_model.g.dart';

@HiveType(typeId: 0)
class Survey extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String title;

  @HiveField(2)
  final String? description;

  @HiveField(3)
  final String status; // draft, active, archived

  @HiveField(4)
  final int version;

  @HiveField(5)
  final int? questionCount;

  @HiveField(6)
  final DateTime? createdAt;

  @HiveField(7)
  final DateTime? dueDate;

  // Response metadata (calculated locally or fetched from /responses/me)
  @HiveField(8)
  String? latestResponseStatus; // draft, submitted, approved, rejected

  @HiveField(9)
  String? latestResponseId;

  Survey({
    required this.id,
    required this.title,
    this.description,
    required this.status,
    required this.version,
    this.questionCount,
    this.createdAt,
    this.dueDate,
    this.latestResponseStatus,
    this.latestResponseId,
  });

  factory Survey.fromJson(Map<String, dynamic> json) {
    return Survey(
      id: json['id'],
      title: json['title'],
      description: json['description'],
      status: json['status'],
      version: json['version'],
      questionCount: json['question_count'],
      createdAt: json['created_at'] != null ? DateTime.parse(json['created_at']) : null,
      dueDate: json['due_date'] != null ? DateTime.parse(json['due_date']) : null,
    );
  }

  bool get canOpen => 
    status.toLowerCase() == 'active' || 
    latestResponseStatus == 'draft' || 
    latestResponseStatus == 'rejected';
}
