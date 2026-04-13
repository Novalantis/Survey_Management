import 'api_client.dart';

class ResponseService {
  final ApiClient _apiClient;

  ResponseService(this._apiClient);

  Future<bool> submitResponse(Map<String, dynamic> payload) async {
    try {
      final response = await _apiClient.dio.post('/responses/', data: payload);
      return response.data['success'] == true;
    } catch (e) {
      rethrow;
    }
  }

  Future<List<Map<String, dynamic>>> fetchMyResponses() async {
    try {
      final response = await _apiClient.dio.get('/responses/me/');
      if (response.data['success'] == true) {
        return List<Map<String, dynamic>>.from(response.data['data']);
      }
      return [];
    } catch (e) {
      rethrow;
    }
  }
}
