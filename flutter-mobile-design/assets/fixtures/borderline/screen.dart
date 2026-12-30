import 'package:flutter/material.dart';

class LotCard extends StatelessWidget {
  const LotCard({super.key, required this.copy, required this.lot});

  final LotCopy copy;
  final Lot lot;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).extension<AppColors>()!;
    return Card(
      color: colors.surface,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(lot.name, style: Theme.of(context).textTheme.titleMedium),
          Text(lot.roastDate, style: TextStyle(fontSize: 15, color: colors.muted)),
          Text(copy.price(lot.price), style: Theme.of(context).textTheme.bodyLarge),
        ],
      ),
    );
  }
}
