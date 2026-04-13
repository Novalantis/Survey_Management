import 'package:flutter/material.dart';

class UIProvider with ChangeNotifier {
  String? _errorMessage;
  String? _successMessage;

  String? get errorMessage => _errorMessage;
  String? get successMessage => _successMessage;

  void showError(String message) {
    _errorMessage = message;
    notifyListeners();
  }

  void showSuccess(String message) {
    _successMessage = message;
    notifyListeners();
  }

  void clearMessages() {
    _errorMessage = null;
    _successMessage = null;
    notifyListeners();
  }
}
