import 'package:flutter/material.dart';

class DeparturesScreen extends StatelessWidget {
  const DeparturesScreen({super.key, required this.copy, required this.rows});

  final DeparturesCopy copy;
  final List<DepartureRow> rows;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).extension<AppColors>()!;
    final space = Theme.of(context).extension<AppSpace>()!;
    return Scaffold(
      backgroundColor: colors.surface,
      body: SafeArea(
        child: Padding(
          padding: EdgeInsets.all(space.md),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(copy.title, style: Theme.of(context).textTheme.titleLarge),
              SizedBox(height: space.sm),
              for (final row in rows)
                ListTile(
                  title: Text(row.landing),
                  subtitle: Text(row.note),
                  trailing: Text(row.time, style: TextStyle(color: colors.accent)),
                ),
              if (rows.isEmpty) Text(copy.empty, style: TextStyle(color: colors.danger)),
              const Divider(color: colors.outline),
              Text(copy.footnote, style: TextStyle(color: colors.text)),
            ],
          ),
        ),
      ),
    );
  }
}
