// A shape to copy, not a drop-in: the names follow the project's own layers.
// Cache-first list: a stored page paints with no spinner, the network result
// replaces it when it arrives, and a failure shows the screen's ordinary error
// state. Nothing here is web- or desktop-specific; see references/platforms.md.

import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:hive_ce/hive.dart';

class Order {
  const Order({required this.id, required this.title});

  final String id;
  final String title;

  factory Order.fromJson(Map<String, dynamic> json) =>
      Order(id: json['id'] as String, title: json['title'] as String);

  Map<String, dynamic> toJson() => {'id': id, 'title': title};
}

class CachedOrders {
  const CachedOrders(this.rows, this.at);

  final List<Order> rows;
  final DateTime at;
}

/// The nearest owner of the read and the write in this example: the cubit owns
/// it, because this project has no repository. With one, the cache lives there.
class OrderCache {
  OrderCache(this._box);

  final Box<String> _box;

  static const _schema = 'v1';
  String _key(String userId, int page) => '$_schema|orders|page=$page|user=$userId';

  CachedOrders? read(String userId, int page) {
    final raw = _box.get(_key(userId, page));
    if (raw == null) return null;
    final map = jsonDecode(raw) as Map<String, dynamic>;
    return CachedOrders(
      (map['rows'] as List)
          .map((row) => Order.fromJson(row as Map<String, dynamic>))
          .toList(),
      DateTime.parse(map['at'] as String),
    );
  }

  Future<void> write(String userId, int page, List<Order> rows) => _box.put(
        _key(userId, page),
        jsonEncode({
          'rows': rows.map((row) => row.toJson()).toList(),
          'at': DateTime.now().toIso8601String(),
        }),
      );

  /// Called from the file that owns sign-out, next to the session clear.
  Future<void> clearUser(String userId) async {
    final suffix = '|user=$userId';
    final keys = _box.keys.whereType<String>().where((key) => key.endsWith(suffix)).toList();
    for (final key in keys) {
      await _box.delete(key);
    }
  }
}

sealed class OrdersState {
  const OrdersState();
}

class OrdersLoading extends OrdersState {
  const OrdersLoading();
}

class OrdersLoaded extends OrdersState {
  const OrdersLoaded(this.rows, {this.cachedAt, this.fromCache = false});

  final List<Order> rows;
  final DateTime? cachedAt;
  final bool fromCache;
}

class OrdersFailed extends OrdersState {
  const OrdersFailed(this.error);

  final Object error;
}

class OrdersCubit extends Cubit<OrdersState> {
  OrdersCubit(this._cache, this._fetch, this._userId) : super(const OrdersLoading());

  final OrderCache _cache;
  final Future<List<Order>> Function(int page) _fetch;
  final String _userId;

  Future<void> load({int page = 0}) async {
    final hit = _cache.read(_userId, page);
    if (hit != null) {
      emit(OrdersLoaded(hit.rows, cachedAt: hit.at, fromCache: true));
    }

    try {
      final rows = await _fetch(page);
      await _cache.write(_userId, page, rows);
      emit(OrdersLoaded(rows));
    } catch (error) {
      if (hit != null) return; // online with cache: the cached paint stands until a retry
      emit(OrdersFailed(error));
    }
  }
}

class OrdersScreen extends StatelessWidget {
  const OrdersScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<OrdersCubit, OrdersState>(
      builder: (context, state) => switch (state) {
        OrdersLoading() => const Center(child: CircularProgressIndicator()),
        OrdersLoaded(:final rows) => ListView.builder(
            itemCount: rows.length,
            itemBuilder: (context, i) => ListTile(title: Text(rows[i].title)),
          ),
        OrdersFailed(:final error) => Center(child: Text('Could not load: $error')),
      },
    );
  }
}
