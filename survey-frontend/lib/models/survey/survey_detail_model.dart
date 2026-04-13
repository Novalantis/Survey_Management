import 'package:hive/hive.dart';
import 'question_model.dart';

part 'survey_detail_model.g.dart';

@HiveType(typeId: 1)
class SurveyDetailModel extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String title;

  @HiveField(2)
  final String? description;

  @HiveField(3)
  final int version;

  @HiveField(4)
  final List<QuestionModel> questions;

  @HiveField(5)
  final Map<String, dynamic>? metadata;

  SurveyDetailModel({
    required this.id,
    required this.title,
    this.description,
    required this.version,
    required this.questions,
    this.metadata,
  });

  factory SurveyDetailModel.fromJson(Map<String, dynamic> json) {
    return SurveyDetailModel(
      id: json['id'],
      title: json['title'],
      description: json['description'],
      version: json['version'],
      questions: (json['questions'] as List? ?? [])
          .map((q) => QuestionModel.fromJson(q))
          .toList(),
      metadata: json['metadata_json'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'description': description,
      'version': version,
      'questions': questions.map((q) => q.toJson()).toList(),
      'metadata_json': metadata,
    };
  }
}
