// ignore_for_file: avoid_print

import 'dart:convert';

void main() {
  String body = '{"error":"Email not registered. Please enter a valid registered email."}';
  dynamic data = jsonDecode(body);
  
  Map<String, dynamic> response = {
    'error': data is Map<String, dynamic> ? data : {'message': data},
    'status': 404,
  };
  
  String errorMsg = 'Password reset request failed. Try again.';
  final errorData = response['error'];
  if (errorData is Map) {
    if (errorData.containsKey('error')) {
      errorMsg = errorData['error'].toString();
    } else if (errorData.isNotEmpty) {
      errorMsg = errorData.values.first.toString();
    }
  } else if (errorData != null) {
    errorMsg = errorData.toString();
  }
  
  print("Parsed errorMsg: $errorMsg");
}
