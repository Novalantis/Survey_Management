// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'response_model.dart';

// **************************************************************************
// TypeAdapterGenerator
// **************************************************************************

class ResponseModelAdapter extends TypeAdapter<ResponseModel> {
  @override
  final int typeId = 5;

  @override
  ResponseModel read(BinaryReader reader) {
    final numOfFields = reader.readByte();
    final fields = <int, dynamic>{
      for (int i = 0; i < numOfFields; i++) reader.readByte(): reader.read(),
    };
    return ResponseModel(
      id: fields[0] as String,
      surveyId: fields[1] as String,
      surveyTitle: fields[2] as String,
      status: fields[3] as String,
      surveyVersion: fields[4] as String,
      submittedAt: fields[5] as DateTime,
      latitude: fields[6] as double?,
      longitude: fields[7] as double?,
      locationCapturedAt: fields[8] as DateTime?,
      digitalSignatureUrl: fields[9] as String?,
      answers: (fields[10] as List).cast<ResponseAnswerModel>(),
      syncId: fields[11] as String,
    );
  }

  @override
  void write(BinaryWriter writer, ResponseModel obj) {
    writer
      ..writeByte(12)
      ..writeByte(0)
      ..write(obj.id)
      ..writeByte(1)
      ..write(obj.surveyId)
      ..writeByte(2)
      ..write(obj.surveyTitle)
      ..writeByte(3)
      ..write(obj.status)
      ..writeByte(4)
      ..write(obj.surveyVersion)
      ..writeByte(5)
      ..write(obj.submittedAt)
      ..writeByte(6)
      ..write(obj.latitude)
      ..writeByte(7)
      ..write(obj.longitude)
      ..writeByte(8)
      ..write(obj.locationCapturedAt)
      ..writeByte(9)
      ..write(obj.digitalSignatureUrl)
      ..writeByte(10)
      ..write(obj.answers)
      ..writeByte(11)
      ..write(obj.syncId);
  }

  @override
  int get hashCode => typeId.hashCode;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is ResponseModelAdapter &&
          runtimeType == other.runtimeType &&
          typeId == other.typeId;
}

class ResponseAnswerModelAdapter extends TypeAdapter<ResponseAnswerModel> {
  @override
  final int typeId = 6;

  @override
  ResponseAnswerModel read(BinaryReader reader) {
    final numOfFields = reader.readByte();
    final fields = <int, dynamic>{
      for (int i = 0; i < numOfFields; i++) reader.readByte(): reader.read(),
    };
    return ResponseAnswerModel(
      questionId: fields[0] as String,
      answerText: fields[1] as String?,
      answerNumeric: fields[2] as double?,
      answerFileUrl: fields[3] as String?,
      options: (fields[4] as List?)?.cast<String>(),
      answerJson: (fields[5] as Map?)?.cast<String, dynamic>(),
    );
  }

  @override
  void write(BinaryWriter writer, ResponseAnswerModel obj) {
    writer
      ..writeByte(6)
      ..writeByte(0)
      ..write(obj.questionId)
      ..writeByte(1)
      ..write(obj.answerText)
      ..writeByte(2)
      ..write(obj.answerNumeric)
      ..writeByte(3)
      ..write(obj.answerFileUrl)
      ..writeByte(4)
      ..write(obj.options)
      ..writeByte(5)
      ..write(obj.answerJson);
  }

  @override
  int get hashCode => typeId.hashCode;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is ResponseAnswerModelAdapter &&
          runtimeType == other.runtimeType &&
          typeId == other.typeId;
}
