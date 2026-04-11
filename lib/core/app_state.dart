import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

class AppState extends ChangeNotifier {
  String? _token;
  String? _refreshToken;
  String? _username;
  String? _userType;
  int? _userId;
  String _baseUrl = 'https://smart-laundy-backend.onrender.com';
  List<Map<String, dynamic>> _bagItems = [];

  String? get token => _token;
  String? get refreshToken => _refreshToken;
  String? get username => _username;
  String? get userType => _userType;
  int? get userId => _userId;
  String get baseUrl => _baseUrl;
  bool get isAuthenticated => _token != null && _token!.isNotEmpty;
  bool get isAdmin => _userType == 'ADMIN';
  bool get isDriver => _userType == 'DRIVER';
  List<Map<String, dynamic>> get bagItems => _bagItems;
  double get bagTotal => _bagItems.fold(0, (sum, item) => sum + (item['price'] ?? 0));

  Future<void> loadFromStorage() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('token');
    _refreshToken = prefs.getString('refreshToken');
    _username = prefs.getString('username');
    _userType = prefs.getString('userType');
    _userId = prefs.getInt('userId');
    _baseUrl = prefs.getString('baseUrl') ?? _baseUrl;
    notifyListeners();
  }

  Future<void> setToken(String token) async {
    _token = token;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('token', token);
    notifyListeners();
  }

  Future<void> setSession(String token, String refreshToken, String userType, String username, int userId) async {
    _token = token;
    _refreshToken = refreshToken;
    _userType = userType;
    _username = username;
    _userId = userId;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('token', token);
    await prefs.setString('refreshToken', refreshToken);
    await prefs.setString('userType', userType);
    await prefs.setString('username', username);
    await prefs.setInt('userId', userId);
    notifyListeners();
  }

  Future<void> setBaseUrl(String url) async {
    _baseUrl = url.trim().isEmpty ? _baseUrl : url.trim();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('baseUrl', _baseUrl);
    notifyListeners();
  }

  Future<void> logout() async {
    _token = null;
    _refreshToken = null;
    _username = null;
    _userType = null;
    _userId = null;
    _bagItems = [];
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token');
    await prefs.remove('refreshToken');
    await prefs.remove('username');
    await prefs.remove('userType');
    await prefs.remove('userId');
    notifyListeners();
  }

  void addToBag(Map<String, dynamic> item) {
    _bagItems.add(item);
    notifyListeners();
  }

  void clearBag() {
    _bagItems = [];
    notifyListeners();
  }
}
