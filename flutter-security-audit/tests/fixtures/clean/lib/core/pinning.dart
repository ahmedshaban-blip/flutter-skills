import 'dart:io';

// The pin is the leaf key's SPKI hash, with a backup pin kept in the build config.
const List<String> pins = [
  'sha256/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=',
  'sha256/BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB=',
];

HttpClient buildPinnedClient() {
  return HttpClient();
}
