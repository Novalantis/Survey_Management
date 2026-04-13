import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/auth_service.dart';
import '../models/user.dart';

class AuthProvider with ChangeNotifier {
  final AuthService _authService;
  User? _currentUser;
  bool _isLoading = false;
  bool _isAuthenticated = false;

  AuthProvider(this._authService);

  User? get currentUser => _currentUser;
  bool get isLoading => _isLoading;
  bool get isAuthenticated => _isAuthenticated;

  Future<void> checkInitialAuth() async {
    _isLoading = true;
    notifyListeners();

    final token = await _authService.getAccessToken();
    if (token != null) {
      try {
        _currentUser = await _authService.getMe();
        if (_currentUser != null) {
          _isAuthenticated = true;
        }
      } catch (e) {
        // Token might be invalid or expired
        await _authService.logout();
        _isAuthenticated = false;
      }
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<bool> login(String emailOrPhone, String password, bool rememberMe) async {
    _isLoading = true;
    notifyListeners();

    try {
      final tokens = await _authService.login(emailOrPhone, password);
      if (tokens != null) {
        _currentUser = await _authService.getMe();
        if (_currentUser != null) {
          _isAuthenticated = true;
          
          final prefs = await SharedPreferences.getInstance();
          if (rememberMe) {
            await prefs.setString('remembered_user', emailOrPhone);
          } else {
            await prefs.remove('remembered_user');
          }
          
          _isLoading = false;
          notifyListeners();
          return true;
        }
      }
    } catch (e) {
      // Errors handled by ApiClient/UIProvider
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<bool> signup(Map<String, dynamic> data) async {
    _isLoading = true;
    notifyListeners();

    try {
      final tokens = await _authService.signup(data);
      if (tokens != null) {
        _currentUser = await _authService.getMe();
        if (_currentUser != null) {
          _isAuthenticated = true;
          _isLoading = false;
          notifyListeners();
          return true;
        }
      }
    } catch (e) {
      // Errors handled by ApiClient/UIProvider
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<void> logout() async {
    await _authService.logout();
    _currentUser = null;
    _isAuthenticated = false;
    notifyListeners();
  }

  Future<String?> getRememberedUser() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('remembered_user');
  }
}
