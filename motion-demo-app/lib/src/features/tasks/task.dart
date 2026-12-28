import 'package:flutter/foundation.dart';

/// One task on the list. Plain data: the motion lives in the widgets.
@immutable
class Task {
  const Task({
    required this.id,
    required this.title,
    required this.meta,
    this.done = false,
  });

  final String id;
  final String title;
  final String meta;
  final bool done;

  Task copyWith({bool? done}) => Task(
        id: id,
        title: title,
        meta: meta,
        done: done ?? this.done,
      );
}

/// The screen's content. Six items, so the whole list is a screenful and the
/// stagger is allowed to touch all of it.
const List<Task> sampleTasks = <Task>[
  Task(id: 't1', title: 'Send the invoice to Nahla', meta: 'Work · 9:00'),
  Task(id: 't2', title: 'Book the dentist', meta: 'Home · 12:30'),
  Task(id: 't3', title: 'Review the pull request', meta: 'Work · 16:00', done: true),
  Task(id: 't4', title: 'Pick up the prescription', meta: 'Home · 18:15'),
  Task(id: 't5', title: 'Call the landlord about the boiler', meta: 'Home · 19:00'),
  Task(id: 't6', title: 'Write the weekly update', meta: 'Work · 20:30'),
];
