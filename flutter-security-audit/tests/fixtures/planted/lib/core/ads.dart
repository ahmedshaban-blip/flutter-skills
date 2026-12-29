import 'package:google_mobile_ads/google_mobile_ads.dart';

Future<void> startAds() async {
  await MobileAds.instance.initialize();
}

Future<String?> trackingId() async {
  return null;
}

final advertisingIdValue = 'demo-advertising-id';
