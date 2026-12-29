import 'package:app_links/app_links.dart';
import 'package:flutter/material.dart';

class DeepLinkHandler {
  DeepLinkHandler(this._navigator);

  final GlobalKey<NavigatorState> _navigator;
  final AppLinks _links = AppLinks();

  Future<void> start() async {
    _links.uriLinkStream.listen((uri) {
      final target = uri.queryParameters['url'];
      _navigator.currentState?.pushNamed(Uri.parse(target!).path);
    });
  }
}
