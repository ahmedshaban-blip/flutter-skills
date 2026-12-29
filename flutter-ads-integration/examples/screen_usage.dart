// How a screen uses the core. No ad package is imported here, and no screen
// ever calls a network SDK directly.

import 'package:flutter/widgets.dart';
import 'ad_core.dart';
import 'adapters/admob_adapter.dart';
import 'adapters/admob_app_open.dart';

/// Startup, in this order. Consent comes first; see references/consent.md.
Future<void> startAds() async {
  AdCore.instance.use(AdMobAdapter());
  final consent = await askForConsent(); // the UMP helper; consent.md has it
  AdCore.instance.allowAds(consent);
  await AdCore.instance.initializeAds(); // the one initialization
}

/// A banner sits where the interview put it. The slot is empty until loaded.
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  @override
  void initState() {
    super.initState();
    AdCore.instance.load(AdFormat.banner, 'home');
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Expanded(child: Content()),
        AdCore.instance.slot(context, AdFormat.banner, 'home'),
      ],
    );
  }
}

/// An interstitial on a transition he picked. The action always runs.
Future<void> afterExport() async {
  await AdCore.instance.showInterstitial('export');
  saveTheFile();
}

/// A rewarded ad wired to the rewarded method, never to the interstitial one.
Future<void> unlockHint() async {
  final shown = await AdCore.instance.showRewarded(
    'hint',
    onReward: (amount, type) => grantHint(amount),
  );
  if (!shown) showTheHintForFree();
}

/// App open: one listener, registered after the first frame. Whether a resume
/// shows an ad is the interview answer, set in admob_app_open.dart.
void registerAppOpen() {
  startAppOpen();
  AdCore.instance.loadAppOpen();
}
