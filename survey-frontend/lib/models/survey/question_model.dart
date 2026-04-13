import 'package:hive/hive.dart';
import 'option_model.dart';

part 'question_model.g.dart';

@HiveType(typeId: 2)
class QuestionModel extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String text;

  @HiveField(2)
  final String type;

  @HiveField(3)
  final bool required;

  @HiveField(4)
  final int orderIndex;

  @HiveField(5)
  final List<OptionModel> options;

  @HiveField(6)
  final Map<String, dynamic>? metadata;

  QuestionModel({
    required this.id,
    required this.text,
    required this.type,
    required this.required,
    required this.orderIndex,
    required this.options,
    this.metadata,
  });

  factory QuestionModel.fromJson(Map<String, dynamic> json) {
    return QuestionModel(
      id: json['id'],
      text: json['question_text'],
      type: json['type'],
      required: json['required'] ?? true,
      orderIndex: json['order_index'],
      options: (json['options'] as List? ?? [])
          .map((o) => OptionModel.fromJson(o))
          .toList(),
      metadata: json['metadata_json'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'question_text': text,
      'type': type,
      'required': required,
      'order_index': orderIndex,
      'options': options.map((o) => o.toJson()).toList(),
      'metadata_json': metadata,
    };
  }
}
