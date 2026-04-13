import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'local_db/local_storage.dart';
import 'services/api_client.dart';
import 'services/auth_service.dart';
import 'services/survey_service.dart';
import 'providers/survey_provider.dart';
import 'providers/auth_provider.dart';
import 'providers/ui_provider.dart';
import 'providers/survey_execution_provider.dart';
import 'providers/review_provider.dart';
import 'services/response_service.dart';
import 'repositories/survey_repository.dart';
import 'services/media_service.dart';
import 'providers/sync_provider.dart';
import 'providers/history_provider.dart';
import 'providers/dashboard_provider.dart';
import 'routes/app_routes.dart';
import 'services/sync_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Initialize Local Storage (Hive) - Registers all adapters and opens boxes
  await LocalStorage.init();

  // Initialize Base API Client
  final apiClient = ApiClient(baseUrl: 'http://localhost:8000/api/v1');

  runApp(
    MultiProvider(
      providers: [
        ChangeNotifierProvider<UIProvider>(create: (_) {
          final ui = UIProvider();
          apiClient.onError = ui.showError;
          return ui;
        }),
        Provider<AuthService>(create: (_) => AuthService(apiClient)),
        Provider<SurveyService>(create: (_) => SurveyService(apiClient)),
        Provider<MediaService>(create: (_) => MediaService(apiClient)),
        Provider<SurveyRepository>(
          create: (context) => SurveyRepository(context.read<SurveyService>()),
        ),
        Provider<ResponseService>(create: (_) => ResponseService(apiClient)),
        Provider<SyncService>(
          create: (context) => SyncService(
            context.read<ResponseService>(),
            context.read<MediaService>(),
            context.read<AuthService>(),
          ),
        ),
        ChangeNotifierProvider<AuthProvider>(
          create: (context) => AuthProvider(context.read<AuthService>())..checkInitialAuth(),
        ),
        ChangeNotifierProvider<SurveyProvider>(
          create: (context) => SurveyProvider(
            context.read<SurveyRepository>(),
            context.read<ResponseService>(),
          ),
        ),
        ChangeNotifierProvider<SurveyExecutionProvider>(
          create: (context) => SurveyExecutionProvider(
            context.read<SurveyService>(),
            context.read<ResponseService>(),
            context.read<MediaService>(),
          ),
        ),
        ChangeNotifierProvider<ReviewProvider>(
          create: (context) => ReviewProvider(
            context.read<SyncService>(),
            context.read<SyncProvider>(),
          ),
        ),
        ChangeNotifierProvider<SyncProvider>(
          create: (context) => SyncProvider(context.read<SyncService>()),
        ),
        ChangeNotifierProvider<HistoryProvider>(
          create: (context) => HistoryProvider(apiClient),
        ),
        ChangeNotifierProxyProvider3<SurveyProvider, HistoryProvider, SyncProvider, DashboardProvider>(
          create: (context) => DashboardProvider(
            surveyProvider: context.read<SurveyProvider>(),
            historyProvider: context.read<HistoryProvider>(),
            syncProvider: context.read<SyncProvider>(),
          ),
          update: (context, survey, history, sync, previous) => DashboardProvider(
            surveyProvider: survey,
            historyProvider: history,
            syncProvider: sync,
          ),
        ),
      ],
      child: const SurveyApp(),
    ),
  );
}

class SurveyApp extends StatelessWidget {
  const SurveyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'SURVEY MANAGEMENT',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.blue),
        useMaterial3: true,
      ),
      initialRoute: AppRoutes.login,
      routes: AppRoutes.routes,
    );
  }
}
