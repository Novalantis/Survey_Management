// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'survey_detail_model.dart';

// **************************************************************************
// TypeAdapterGenerator
// **************************************************************************

class SurveyDetailModelAdapter extends TypeAdapter<SurveyDetailModel> {
  @override
  final int typeId = 1;

  @override
  SurveyDetailModel read(BinaryReader reader) {
    final numOfFields = reader.readByte();
    final fields = <int, dynamic>{
      for (int i = 0; i < numOfFields; i++) reader.readByte(): reader.read(),
    };
    return SurveyDetailModel(
      id: fields[0] as String,
      title: fields[1] as String,
      description: fields[2] as String?,
      version: fields[3] as int,
      questions: (fields[4] as List).cast<QuestionModel>(),
      metadata: (fields[5] as Map?)?.cast<String, dynamic>(),
    );
  }

  @override
  void write(BinaryWriter writer, SurveyDetailModel obj) {
    writer
      ..writeByte(6)
      ..writeByte(0)
      ..write(obj.id)
      ..writeByte(1)
      ..write(obj.title)
      ..writeByte(2)
      ..write(obj.description)
      ..writeByte(3)
      ..write(obj.version)
      ..writeByte(4)
      ..write(obj.questions)
      ..writeByte(5)
      ..write(obj.metadata);
  }

  @override
  int get hashCode => typeId.hashCode;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is SurveyDetailModelAdapter &&
          runtimeType == other.runtimeType &&
          typeId == other.typeId;
}
