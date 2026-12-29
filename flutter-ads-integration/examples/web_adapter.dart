// The web adapter. Copy to lib/ads/adapters/web_adapter.dart.
//
// Web is its own path. AdSense or Ad Manager is served through the page: a
// script tag and a div, or a platform view over the same tag. This is not an
// official Flutter plugin and must not be described as one.
//
// The mobile SDK is not imported here, and cannot be: it does not run in a browser.

import 'dart:js_interop';
import 'package:flutter/widgets.dart';
import 'package:web/web.dart' as web;
import '../ad_core.dart';

enum WebRoute { adsense, adManager }

class WebAdAdapter implements AdNetworkAdapter {
  WebAdAdapter({
    required this.publisherId,
    required this.route,
    required this.consentGranted,
  });

  final String publisherId;
  final WebRoute route;

  /// Set by the page's consent platform. No request goes out while this is false.
  final bool Function() consentGranted;

  bool _tagInjected = false;

  @override
  String get id => route == WebRoute.adsense ? 'adsense' : 'ad-manager';

  /// Banner only. Interstitial, rewarded and app open are not part of an
  /// ordinary AdSense page, so they are absent here rather than faked.
  @override
  Set<AdFormat> get supportedFormats => const {AdFormat.banner};

  @override
  Future<void> initialize() async {
    if (_tagInjected) return;
    final script = web.document.createElement('script') as web.HTMLScriptElement;
    script.async = true;
    if (route == WebRoute.adsense) {
      script.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=$publisherId';
      script.setAttribute('crossorigin', 'anonymous');
    } else {
      script.src = 'https://securepubads.g.doubleclick.net/tag/js/gpt.js';
    }
    web.document.head!.append(script);
    _tagInjected = true;
  }

  @override
  AdHandle create(AdFormat format, {required String placement}) {
    if (format != AdFormat.banner) {
      throw UnsupportedError('web serves banner units through the page, not $format');
    }
    return _WebBannerHandle(placement, publisherId, route, consentGranted);
  }
}

class _WebBannerHandle with NonWidgetAd implements AdHandle {
  _WebBannerHandle(this.placement, this.publisherId, this.route, this.consentGranted);

  final String placement;
  final String publisherId;
  final WebRoute route;
  final bool Function() consentGranted;

  web.HTMLDivElement? _slot;
  bool _ready = false;

  @override
  AdFormat get format => AdFormat.banner;
  @override
  bool get isReady => _ready && consentGranted();

  @override
  Future<void> load() async {
    if (!consentGranted()) return;
    _slot?.remove();
    final slot = web.document.createElement('div') as web.HTMLDivElement;
    slot.id = 'ad-slot-$placement';
    // Height is reserved before the ad fills, so the page does not jump.
    slot.style
      ..minHeight = '90px'
      ..width = '100%';
    if (route == WebRoute.adsense) {
      slot.className = 'adsbygoogle';
      slot.setAttribute('data-ad-client', publisherId);
      slot.setAttribute('data-ad-slot', placement);
      slot.setAttribute('data-full-width-responsive', 'true');
    }
    web.document.body!.append(slot);
    _slot = slot;
    if (route == WebRoute.adsense) {
      // The tag fills the slot; a push per slot, once.
      final push = web.window.getProperty('adsbygoogle'.toJS) as JSObject?;
      if (push != null) (push as JSFunction).callAsFunction();
    }
    _ready = true;
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => isReady;

  @override
  void dispose() {
    _slot?.remove();
    _slot = null;
    _ready = false;
  }
}
