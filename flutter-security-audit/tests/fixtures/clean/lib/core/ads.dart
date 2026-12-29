import 'package:google_mobile_ads/google_mobile_ads.dart';
import 'package:google_mobile_ads/ump.dart';

Future<void> startAds() async {
  final params = ConsentRequestParameters();
  ConsentInformation.instance.requestConsentInfoUpdate(params, () async {
    await MobileAds.instance.initialize();
  }, () {});
}
