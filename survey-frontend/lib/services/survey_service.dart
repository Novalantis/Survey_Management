import '../models/survey/survey_model.dart';
import '../models/survey/survey_detail_model.dart';
import 'api_client.dart';

class SurveyService {
  final ApiClient _apiClient;

  SurveyService(this._apiClient);

  Future<List<Survey>> fetchSurveys() async {
    final response = await _apiClient.dio.get('/surveys');
    
    // ApiClient already flattens the envelope and returns the 'data' part
    if (response.data is List) {
      return (response.data as List)
          .map((json) => Survey.fromJson(json))
          .toList();
    }
    
    return [];
  }

  Future<SurveyDetailModel?> fetchSurveyDetail(String id) async {
    final response = await _apiClient.dio.get('/surveys/$id');
    if (response.statusCode == 200) {
      return SurveyDetailModel.fromJson(response.data);
    }
    return null;
  }
}
