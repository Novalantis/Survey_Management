// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'draft_response_model.dart';

// **************************************************************************
// TypeAdapterGenerator
// **************************************************************************

class DraftResponseAdapter extends TypeAdapter<DraftResponse> {
  @override
  final int typeId = 4;

  @override
  DraftResponse read(BinaryReader reader) {
    final numOfFields = reader.readByte();
    final fields = <int, dynamic>{
      for (int i = 0; i < numOfFields; i++) reader.readByte(): reader.read(),
    };
    return DraftResponse(
      surveyId: fields[0] as String,
      syncId: fields[1] as String,
      answers: (fields[2] as Map).cast<String, dynamic>(),
      status: fields[3] as String,
      createdAt: fields[4] as DateTime,
      updatedAt: fields[5] as DateTime,
      latitude: fields[6] as double?,
      longitude: fields[7] as double?,
      locationCapturedAt: fields[8] as DateTime?,
      digitalSignatureUrl: fields[9] as String?,
      syncStatus: fields[10] as String,
      surveyVersion: fields[11] as String,
      reviewerComments: (fields[12] as List?)
          ?.map((dynamic e) => (e as Map).cast<String, dynamic>())
          ?.toList(),
    );
  }

  @override
  void write(BinaryWriter writer, DraftResponse obj) {
    writer
      ..writeByte(13)
      ..writeByte(0)
      ..write(obj.surveyId)
      ..writeByte(1)
      ..write(obj.syncId)
      ..writeByte(2)
      ..write(obj.answers)
      ..writeByte(3)
      ..write(obj.status)
      ..writeByte(4)
      ..write(obj.createdAt)
      ..writeByte(5)
      ..write(obj.updatedAt)
      ..writeByte(6)
      ..write(obj.latitude)
      ..writeByte(7)
      ..write(obj.longitude)
      ..writeByte(8)
      ..write(obj.locationCapturedAt)
      ..writeByte(9)
      ..write(obj.digitalSignatureUrl)
      ..writeByte(10)
      ..write(obj.syncStatus)
      ..writeByte(11)
      ..write(obj.surveyVersion)
      ..writeByte(12)
      ..write(obj.reviewerComments);
  }

  @override
  int get hashCode => typeId.hashCode;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is DraftResponseAdapter &&
          runtimeType == other.runtimeType &&
          typeId == other.typeId;
}
