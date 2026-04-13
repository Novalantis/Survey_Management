import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../models/user.dart';
import '../models/auth_tokens.dart';
import 'api_client.dart';

class AuthService {
  final ApiClient _apiClient;
  final FlutterSecureStorage _storage = const FlutterSecureStorage();

  AuthService(this._apiClient);

  Future<AuthTokens?> login(String emailOrPhone, String password) async {
    final response = await _apiClient.dio.post('/auth/login', data: {
      'email_or_phone': emailOrPhone,
      'password': password,
    });

    if (response.statusCode == 200 || response.statusCode == 201) {
      final tokens = AuthTokens.fromJson(response.data);
      await _storage.write(key: 'access_token', value: tokens.accessToken);
      await _storage.write(key: 'refresh_token', value: tokens.refreshToken);
      return tokens;
    }
    return null;
  }

  Future<AuthTokens?> signup(Map<String, dynamic> signupData) async {
    final response = await _apiClient.dio.post('/auth/signup', data: signupData);

    if (response.statusCode == 200 || response.statusCode == 201) {
      final tokens = AuthTokens.fromJson(response.data);
      await _storage.write(key: 'access_token', value: tokens.accessToken);
      await _storage.write(key: 'refresh_token', value: tokens.refreshToken);
      return tokens;
    }
    return null;
  }

  Future<User?> getMe() async {
    final response = await _apiClient.dio.get('/users/me');
    if (response.statusCode == 200) {
      return User.fromJson(response.data);
    }
    return null;
  }

  Future<void> logout() async {
    await _storage.delete(key: 'access_token');
    await _storage.delete(key: 'refresh_token');
  }

  Future<String?> getAccessToken() async {
    return await _storage.read(key: 'access_token');
  }

  Future<bool> refreshToken() async {
    final refreshToken = await _storage.read(key: 'refresh_token');
    if (refreshToken == null) return false;

    try {
      final response = await _apiClient.dio.post('/auth/refresh', data: {
        'refresh_token': refreshToken,
      });

      if (response.statusCode == 200 || response.statusCode == 201) {
        final tokens = AuthTokens.fromJson(response.data);
        await _storage.write(key: 'access_token', value: tokens.accessToken);
        await _storage.write(key: 'refresh_token', value: tokens.refreshToken);
        return true;
      }
    } catch (e) {
      debugPrint('Token refresh failed: $e');
    }
    return false;
  }
}
