// What a real app's widgets are classified as. The probe imports
// material_ui and cupertino_ui; a pre-migration app imports
// package:flutter/material.dart and package:flutter/cupertino.dart, whose
// classes are different types with the same names. This screen is built from
// the framework's copies on purpose, so the classifier is measured against
// what apps actually use.
//
// The Column is the Scaffold's body and the ListView sits inside an Expanded,
// so both are under a component wrapper. That is the case that used to
// vanish from the dump: an element whose render object its parent already
// reported was skipped, and the widget below it with it.
// Run: flutter test test/material_kinds_test.dart
import 'package:flutter/cupertino.dart';
import 'package:flutter/material.dart';

import 'package:flutter_test/flutter_test.dart';

import '../../spec_harness.dart';

class FrameworkKindsApp extends StatelessWidget {
  const FrameworkKindsApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      home: Scaffold(
        body: Column(
          children: <Widget>[
            const Text('heading'),
            ElevatedButton(onPressed: () {}, child: const Text('elevated')),
            TextButton(onPressed: () {}, child: const Text('text')),
            IconButton(onPressed: () {}, icon: const Icon(Icons.star)),
            CupertinoButton(
              onPressed: () {},
              child: const Text('cupertino'),
            ),
            const TextField(),
            const Icon(Icons.add),
            const Divider(),
            Row(children: const <Widget>[Text('in a row')]),
            Expanded(
                child: ListView(children: const <Widget>[Text('item')]),
            ),
            ],
          ),
        ),
    );
  }
}

void main() {
  testWidgets('classifies the widgets a real app builds', (tester) async {
    final spec = await captureSpec(
      tester,
      app: const FrameworkKindsApp(),
      screen: 'framework-kinds',
      size: const Size(390, 844),
      dpr: 3,
      outDir: 'uispec-out',
      golden: false,
    );
    final kinds = <String, String>{};
    for (final raw in (spec['elements'] as List<dynamic>)) {
      final element = raw as Map<String, Object?>;
      kinds['${element['type']}'] = '${element['kind']}';
    }
    // ignore: avoid_print
    print('KINDS ${kinds.entries.map((e) => '${e.key}=${e.value}').join(' ')}');
    expect(kinds['ElevatedButton'], 'button');
    expect(kinds['TextButton'], 'button');
    expect(kinds['IconButton'], 'button');
    expect(kinds['CupertinoButton'], 'button');
    expect(kinds['TextField'], 'input');
    expect(kinds['Icon'], 'icon');
    expect(kinds['Divider'], 'divider');
    expect(kinds['Column'], 'col');
    expect(kinds['Row'], 'row');
    expect(kinds['ListView'], 'scroll');
  });
}
