// state.onboarding, state.onboarding-done - three pages, one hero moment, and a
// finish that settles instead of cutting. Shown once, never on every launch.
import 'package:material_ui/material_ui.dart';

class Onboarding extends StatefulWidget {
  const Onboarding({super.key, required this.onFinish});

  final VoidCallback onFinish;

  @override
  State<Onboarding> createState() => _OnboardingState();
}

class _OnboardingState extends State<Onboarding> {
  final _controller = PageController();
  int _page = 0;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: PageView(
                controller: _controller,
                onPageChanged: (i) => setState(() => _page = i),
                children: const [
                  _Step(icon: Icons.bolt, title: 'Fast by default', body: 'Every screen loads with what it has.'),
                  _Step(icon: Icons.lock_outline, title: 'Private', body: 'Nothing leaves the device unasked.'),
                  _Step(icon: Icons.check, title: 'Ready', body: 'That is all there is to it.'),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(24),
              child: Row(
                children: [
                  for (var i = 0; i < 3; i++)
                    AnimatedContainer(
                      duration: reduce ? Duration.zero : const Duration(milliseconds: 200),
                      curve: Curves.easeOutCubic,
                      margin: const EdgeInsets.only(right: 6),
                      height: 6,
                      width: i == _page ? 20 : 6,
                      decoration: BoxDecoration(
                        color: i == _page ? Theme.of(context).colorScheme.primary : Theme.of(context).colorScheme.outlineVariant,
                        borderRadius: BorderRadius.circular(3),
                      ),
                    ),
                  const Spacer(),
                  FilledButton(
                    onPressed: () {
                      if (_page < 2) {
                        _controller.nextPage(
                          duration: reduce ? Duration.zero : const Duration(milliseconds: 380),
                          curve: Curves.easeOutCubic,
                        );
                      } else {
                        widget.onFinish();
                      }
                    },
                    child: Text(_page < 2 ? 'Next' : 'Start'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Step extends StatelessWidget {
  const _Step({required this.icon, required this.title, required this.body});

  final IconData icon;
  final String title;
  final String body;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, size: 64, color: Theme.of(context).colorScheme.primary),
            const SizedBox(height: 24),
            Text(title, style: Theme.of(context).textTheme.headlineSmall),
            const SizedBox(height: 8),
            Text(body, textAlign: TextAlign.center),
          ],
        ),
      );
}
