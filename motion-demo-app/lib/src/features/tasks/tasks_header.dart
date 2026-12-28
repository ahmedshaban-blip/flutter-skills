import 'package:material_ui/material_ui.dart';

import '../../design/design_tokens.dart';
import '../../widgets/fade_in_surface.dart';

/// The top of the screen: a greeting, the day's progress, and the one hero
/// surface, which fades in over its placeholder (`media.image-fade`).
class TasksHeader extends StatelessWidget {
  const TasksHeader({
    super.key,
    required this.doneCount,
    required this.total,
  });

  final int doneCount;
  final int total;

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    final ColorScheme scheme = theme.colorScheme;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: <Widget>[
        Text('Good evening', style: theme.textTheme.bodyMedium),
        const SizedBox(height: 4),
        Text(
          'Three things left today',
          style: theme.textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 16),
        ClipRRect(
          borderRadius: const BorderRadius.all(Radius.circular(DesignTokens.radiusCard)),
          child: SizedBox(
            height: 148,
            child: FadeInSurface(
              placeholder: ColoredBox(color: scheme.surfaceContainerHighest),
              child: DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: <Color>[scheme.primary, scheme.tertiary],
                  ),
                ),
                child: Padding(
                  padding: DesignTokens.cardPadding,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisAlignment: MainAxisAlignment.end,
                    children: <Widget>[
                      Text(
                        '$doneCount / $total done',
                        style: theme.textTheme.headlineMedium?.copyWith(
                          color: scheme.onPrimary,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        'The rest of the day, in one place',
                        style: theme.textTheme.bodyMedium?.copyWith(color: scheme.onPrimary),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}
