import 'dart:io';

HttpClient buildClient() {
  return HttpClient()
    ..badCertificateCallback = (cert, host, port) => true;
}
