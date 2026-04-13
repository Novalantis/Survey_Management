import 'package:hive/hive.dart';

part 'option_model.g.dart';

@HiveType(typeId: 3)
class OptionModel extends HiveObject {
  @HiveField(0)
  final String id;

  @HiveField(1)
  final String optionText;

  String get text => optionText;

  @HiveField(2)
  final String value;

  @HiveField(3)
  final int orderIndex;

  OptionModel({
    required this.id,
    required this.optionText,
    required this.value,
    required this.orderIndex,
  });

  factory OptionModel.fromJson(Map<String, dynamic> json) {
    return OptionModel(
      id: json['id'],
      optionText: json['option_text'],
      value: json['value'],
      orderIndex: json['order_index'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'option_text': optionText,
      'value': value,
      'order_index': orderIndex,
    };
  }
}
