import 'package:hive/hive.dart';

part 'approval_history_model.g.dart';

@HiveType(typeId: 7)
class ApprovalHistoryModel extends HiveObject {
  @HiveField(0)
  final String reviewerName;

  @HiveField(1)
  final String comment;

  @HiveField(2)
  final String? reason;

  @HiveField(3)
  final DateTime createdAt;

  @HiveField(4)
  final String? questionId; // Optional: if comment is specifically for a question

  ApprovalHistoryModel({
    required this.reviewerName,
    required this.comment,
    this.reason,
    required this.createdAt,
    this.questionId,
  });

  factory ApprovalHistoryModel.fromJson(Map<String, dynamic> json) {
    return ApprovalHistoryModel(
      reviewerName: json['reviewer_name'] ?? 'Reviewer',
      comment: json['comment'] ?? '',
      reason: json['reason'],
      createdAt: DateTime.parse(json['created_at']),
      questionId: json['question_id'],
    );
  }
}
