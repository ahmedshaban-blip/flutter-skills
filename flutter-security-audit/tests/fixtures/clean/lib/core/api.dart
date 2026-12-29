import 'package:http/http.dart' as http;

class Api {
  static const String baseUrl = 'https://api.demo.example/v1';
  static const String apiKey = String.fromEnvironment('API_KEY');

  static Future<void> refresh(String session) async {
    debugPrint('session refreshed');
    await http.get(Uri.parse('$baseUrl/session'));
  }
}
