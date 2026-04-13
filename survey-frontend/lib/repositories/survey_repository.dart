import 'package:hive/hive.dart';
import '../models/survey/survey_model.dart';
import '../services/survey_service.dart';

class SurveyRepository {
  final SurveyService _surveyService;
  static const String boxName = 'surveys';

  SurveyRepository(this._surveyService);

  Future<List<Survey>> getSurveys({bool refresh = false}) async {
    final Box<Survey> box = await Hive.openBox<Survey>(boxName);

    if (!refresh && box.isNotEmpty) {
      return box.values.toList();
    }

    try {
      final surveys = await _surveyService.fetchSurveys();
      
      // Clear and cache new data
      await box.clear();
      final Map<String, Survey> surveyMap = {
        for (var s in surveys) s.id: s
      };
      await box.putAll(surveyMap);
      
      return surveys;
    } catch (e) {
      // If refresh fails but we have cached data, return cached data
      if (box.isNotEmpty) {
        return box.values.toList();
      }
      rethrow;
    }
  }

  Future<void> clearCache() async {
    final Box<Survey> box = await Hive.openBox<Survey>(boxName);
    await box.clear();
  }
}
