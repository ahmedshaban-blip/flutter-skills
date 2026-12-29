import 'package:app_links/app_links.dart';
import 'package:flutter/material.dart';

class DeepLinkHandler {
  DeepLinkHandler(this._navigator, this._session);

  static const List<String> allowedHosts = ['app.demo.example'];
  static const List<String> allowedRoutes = ['/home', '/orders'];

  final GlobalKey<NavigatorState> _navigator;
  final Session _session;
  final AppLinks _links = AppLinks();

  Future<void> start() async {
    _links.uriLinkStream.listen((uri) {
      if (!allowedHosts.contains(uri.host)) {
        return;
      }
      if (!allowedRoutes.contains(uri.path)) {
        return;
      }
      if (!_session.isSignedIn) {
        return;
      }
      _navigator.currentState?.pushNamed(uri.path);
    });
  }
}

class Session {
  bool get isSignedIn => true;
}
