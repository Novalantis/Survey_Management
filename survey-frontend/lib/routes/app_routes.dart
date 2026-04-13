import 'package:flutter/material.dart';
import '../screens/auth/login_screen.dart';
import '../screens/auth/register_screen.dart';
import '../screens/dashboard/assigned_surveys_screen.dart';
import '../screens/profile/profile_screen.dart';
import '../screens/sync/offline_sync_screen.dart';

import '../screens/dashboard/survey_list_screen.dart';
import '../screens/survey_execution/survey_player_screen.dart';
import '../screens/history/submission_history_screen.dart';
import '../screens/survey_execution/review_screen.dart';

class AppRoutes {
  static const String login = '/login';
  static const String register = '/register';
  static const String dashboard = '/dashboard';
  static const String surveyPlayer = '/survey_player';
  static const String review = '/review';
  static const String assignedSurveys = '/assigned_surveys';
  static const String profile = '/profile';
  static const String sync = '/sync';
  static const String history = '/history';

  static Map<String, WidgetBuilder> get routes => {
        login: (context) => const LoginScreen(),
        register: (context) => const RegisterScreen(),
        dashboard: (context) => const SurveyListScreen(),
        surveyPlayer: (context) => const SurveyPlayerScreen(),
        review: (context) => const ReviewScreen(),
        assignedSurveys: (context) => const AssignedSurveysScreen(),
        profile: (context) => const ProfileScreen(),
        sync: (context) => const OfflineSyncScreen(),
        history: (context) => const SubmissionHistoryScreen(),
      };
}
