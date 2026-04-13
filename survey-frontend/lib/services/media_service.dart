import 'dart:io';
import 'package:dio/dio.dart';
import 'api_client.dart';

class MediaService {
  final ApiClient _apiClient;

  MediaService(this._apiClient);

  Future<String> uploadMedia(File file) async {
    try {
      String fileName = file.path.split('/').last;
      FormData formData = FormData.fromMap({
        "file": await MultipartFile.fromFile(file.path, filename: fileName),
      });

      final response = await _apiClient.dio.post('/media/upload', data: formData);
      return response.data['url'];
    } catch (e) {
      rethrow;
    }
  }
}
