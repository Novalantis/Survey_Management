import 'package:hive_flutter/hive_flutter.dart';
import '../models/survey/survey_model.dart';
import '../models/survey/survey_detail_model.dart';
import '../models/survey/question_model.dart';
import '../models/survey/option_model.dart';
import '../models/response/draft_response_model.dart';
import '../models/response/response_model.dart';
import '../models/response/approval_history_model.dart';

class LocalStorage {
  static Future<void> init() async {
    await Hive.initFlutter();
    
    // Register Adapters
    Hive.registerAdapter(SurveyAdapter());
    Hive.registerAdapter(SurveyDetailModelAdapter());
    Hive.registerAdapter(QuestionModelAdapter());
    Hive.registerAdapter(OptionModelAdapter());
    Hive.registerAdapter(DraftResponseAdapter());
    Hive.registerAdapter(ResponseModelAdapter());
    Hive.registerAdapter(ResponseAnswerModelAdapter());
    Hive.registerAdapter(ApprovalHistoryModelAdapter());
    
    // Open boxes
    await Hive.openBox('settings');
    await Hive.openBox('surveys');
    await Hive.openBox('survey_details');
    await Hive.openBox('draft_responses');
    await Hive.openBox('responses');
  }

  static Box get settingsBox => Hive.box('settings');
  static Box get surveysBox => Hive.box('surveys');
  static Box get surveyDetailsBox => Hive.box('survey_details');
  static Box get draftResponsesBox => Hive.box('draft_responses');
  static Box get responsesBox => Hive.box('responses');
}
