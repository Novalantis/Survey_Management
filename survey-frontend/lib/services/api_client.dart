import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

typedef ErrorCallback = void Function(String message);

class ApiClient {
  final Dio _dio;
  final FlutterSecureStorage _storage = const FlutterSecureStorage();
  ErrorCallback? onError;

  ApiClient({required String baseUrl})
      : _dio = Dio(
          BaseOptions(
            baseUrl: baseUrl,
            connectTimeout: const Duration(seconds: 15),
            receiveTimeout: const Duration(seconds: 15),
            headers: {
              'Content-Type': 'application/json',
              'Accept': 'application/json',
            },
          ),
        ) {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await _storage.read(key: 'access_token');
          if (token != null) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          return handler.next(options);
        },
        onResponse: (response, handler) {
          // Flatten ResponseEnvelope if it exists
          if (response.data is Map && response.data['success'] == true) {
            return handler.next(Response(
              requestOptions: response.requestOptions,
              data: response.data['data'],
              statusCode: response.statusCode,
              statusMessage: response.statusMessage,
              headers: response.headers,
              redirects: response.redirects,
              extra: response.extra,
            ));
          }
          return handler.next(response);
        },
        onError: (DioException e, handler) {
          String errorMessage = 'An unexpected error occurred';
          
          if (e.response?.data is Map) {
            final data = e.response!.data as Map;
            if (data['error'] != null && data['error']['message'] != null) {
              errorMessage = data['error']['message'];
            } else if (data['detail'] != null) {
              // Handle FastAPI's default validation error format
              if (data['detail'] is String) {
                errorMessage = data['detail'];
              } else if (data['detail'] is List && data['detail'].isNotEmpty) {
                final firstError = data['detail'][0];
                if (firstError is Map && firstError['msg'] != null) {
                  errorMessage = "${firstError['msg']} (${firstError['loc']?.last ?? ''})";
                } else {
                  errorMessage = data['detail'].toString();
                }
              }
            }
          } else if (e.type == DioExceptionType.connectionTimeout) {
            errorMessage = 'Connection timeout. Please check your internet.';
          } else if (e.type == DioExceptionType.receiveTimeout) {
            errorMessage = 'Server is taking too long to respond.';
          }

          if (onError != null) {
            onError!(errorMessage);
          }

          if (e.response?.statusCode == 401) {
            // Potential auto-logout logic here
          }
          return handler.next(e);
        },
      ),
    );
  }

  Dio get dio => _dio;
}
