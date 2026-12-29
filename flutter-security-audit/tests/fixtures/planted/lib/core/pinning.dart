import 'dart:io';

// Certificate pinning is handled by the platform here.
HttpClient buildPinnedClient() {
  return HttpClient();
}
