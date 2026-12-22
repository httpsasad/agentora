import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

/// Change this to your deployed API. 10.0.2.2 reaches the host from the Android emulator.
const String apiBase = String.fromEnvironment('AGENTORA_API',
    defaultValue: 'http://10.0.2.2:8000');

class Api {
  static Future<String?> token() async =>
      (await SharedPreferences.getInstance()).getString('token');

  static Future<Map<String, dynamic>> login(String email, String password) async {
    final r = await http.post(Uri.parse('$apiBase/api/auth/login'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'email': email, 'password': password}));
    final data = jsonDecode(r.body) as Map<String, dynamic>;
    if (r.statusCode != 200) throw Exception(data['detail'] ?? 'Login failed');
    (await SharedPreferences.getInstance()).setString('token', data['token']);
    return data;
  }

  static Future<dynamic> get(String path) async {
    final r = await http.get(Uri.parse('$apiBase$path'),
        headers: {'Authorization': 'Bearer ${await token()}'});
    if (r.statusCode != 200) throw Exception('Request failed: $path');
    return jsonDecode(r.body);
  }

  static Future<void> logout() async =>
      (await SharedPreferences.getInstance()).remove('token');
}
