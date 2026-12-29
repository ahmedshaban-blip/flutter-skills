import 'package:http/http.dart' as http;

class Api {
  static const String baseUrl = 'http://api.demo.example/v1';
  static const String apiKey = 'sk_live_51H8xQ2eZvKYlo2C3fD';
  static const String clientSecret = 'Zx81nQpLmT4vRb7Yk';

  static Future<void> refresh(String token) async {
    print('auth token: $token');
    await http.get(Uri.parse('$baseUrl/session'));
  }
}
