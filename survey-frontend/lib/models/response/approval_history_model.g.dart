// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'approval_history_model.dart';

// **************************************************************************
// TypeAdapterGenerator
// **************************************************************************

class ApprovalHistoryModelAdapter extends TypeAdapter<ApprovalHistoryModel> {
  @override
  final int typeId = 7;

  @override
  ApprovalHistoryModel read(BinaryReader reader) {
    final numOfFields = reader.readByte();
    final fields = <int, dynamic>{
      for (int i = 0; i < numOfFields; i++) reader.readByte(): reader.read(),
    };
    return ApprovalHistoryModel(
      reviewerName: fields[0] as String,
      comment: fields[1] as String,
      reason: fields[2] as String?,
      createdAt: fields[3] as DateTime,
      questionId: fields[4] as String?,
    );
  }

  @override
  void write(BinaryWriter writer, ApprovalHistoryModel obj) {
    writer
      ..writeByte(5)
      ..writeByte(0)
      ..write(obj.reviewerName)
      ..writeByte(1)
      ..write(obj.comment)
      ..writeByte(2)
      ..write(obj.reason)
      ..writeByte(3)
      ..write(obj.createdAt)
      ..writeByte(4)
      ..write(obj.questionId);
  }

  @override
  int get hashCode => typeId.hashCode;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is ApprovalHistoryModelAdapter &&
          runtimeType == other.runtimeType &&
          typeId == other.typeId;
}
