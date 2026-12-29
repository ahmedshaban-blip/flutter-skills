// What an element is, from the widget that built it and the render object
// behind it. Kinds are the closed set the spec format uses.
import 'package:cupertino_ui/cupertino_ui.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter/rendering.dart';

// The design libraries exist twice. material_ui and cupertino_ui are the
// standalone packages this probe imports; package:flutter/material.dart and
// package:flutter/cupertino.dart still carry their own copies for apps that
// have not migrated, and those copies are different types with the same
// names. An `is` check against the imported copy never matches the other one,
// so a real app's ElevatedButton came back as a plain box. These name sets
// cover whichever copy the app used, without importing it: the name is the
// widget's own type, so it is read, not guessed.
bool _isType(Widget widget, Set<String> names) =>
    names.contains(widget.runtimeType.toString().split('<').first);

const Set<String> _textTypes = <String>{'Text', 'RichText', 'SelectableText'};

const Set<String> _inputTypes = <String>{
  'EditableText',
  'TextField',
  'TextFormField',
  'CupertinoTextField',
  'CupertinoSearchTextField',
};

const Set<String> _iconTypes = <String>{'Icon'};

const Set<String> _imageTypes = <String>{'Image', 'FadeInImage'};

const Set<String> _dividerTypes = <String>{'Divider', 'VerticalDivider'};

const Set<String> _spacerTypes = <String>{'SizedBox', 'LimitedBox', 'Spacer'};

const Set<String> _stackTypes = <String>{'Stack', 'IndexedStack', 'Overlay'};

const Set<String> _scrollTypes = <String>{
  'Scrollable',
  'ListView',
  'GridView',
  'SingleChildScrollView',
  'CustomScrollView',
  'PageView',
};

const Set<String> _interactiveTypes = <String>{
  'ButtonStyleButton',
  'ElevatedButton',
  'TextButton',
  'OutlinedButton',
  'FilledButton',
  'MenuItemButton',
  'IconButton',
  'FloatingActionButton',
  'CupertinoButton',
  'InkWell',
  'GestureDetector',
  'ListTile',
  'Checkbox',
  'CheckboxListTile',
  'Switch',
  'SwitchListTile',
  'Radio',
  'RadioListTile',
  'Chip',
  'ToggleButtons',
  'SegmentedButton',
  'DropdownButton',
  'PopupMenuButton',
  'CupertinoSwitch',
  'CupertinoSlider',
  'CupertinoSegmentedControl',
};

/// The kind of one element: text, box, row, col, stack, scroll, image, icon,
/// input, button, divider, spacer, canvas or unknown.
String specKindOf(Widget widget, RenderObject? render) {
  if (widget is Text ||
      widget is RichText ||
      widget is SelectableText ||
      _isType(widget, _textTypes)) {
    return 'text';
  }
  if (widget is EditableText ||
      widget is TextField ||
      widget is TextFormField ||
      _isType(widget, _inputTypes)) {
    return 'input';
  }
  if (widget is Icon || _isType(widget, _iconTypes)) return 'icon';
  if (widget is Image || widget is FadeInImage || _isType(widget, _imageTypes)) {
    return 'image';
  }
  if (widget is Divider ||
      widget is VerticalDivider ||
      _isType(widget, _dividerTypes)) {
    return 'divider';
  }
  if (widget is SizedBox ||
      widget is LimitedBox ||
      widget is Spacer ||
      _isType(widget, _spacerTypes)) {
    return 'spacer';
  }
  if (widget is Flex) {
    return widget.direction == Axis.horizontal ? 'row' : 'col';
  }
  if (widget is Stack ||
      widget is IndexedStack ||
      widget is Overlay ||
      _isType(widget, _stackTypes)) {
    return 'stack';
  }
  if (specIsScrollable(widget)) return 'scroll';
  if (specIsInteractive(widget)) return 'button';
  if (render is RenderCustomPaint && render is! RenderParagraph) {
    return 'canvas';
  }
  return 'box';
}

/// Whether this element is something a person can act on.
bool specIsInteractive(Widget widget) {
  return widget is ButtonStyleButton ||
      widget is IconButton ||
      widget is FloatingActionButton ||
      widget is CupertinoButton ||
      widget is InkWell ||
      widget is GestureDetector ||
      widget is ListTile ||
      widget is Checkbox ||
      widget is Switch ||
      widget is Radio ||
      widget is Chip ||
      widget is ToggleButtons ||
      widget is DropdownButton ||
      widget is PopupMenuButton ||
      _isType(widget, _interactiveTypes);
}

/// Whether this element scrolls its children.
bool specIsScrollable(Widget widget) {
  return widget is Scrollable ||
      widget is ListView ||
      widget is GridView ||
      widget is SingleChildScrollView ||
      widget is CustomScrollView ||
      widget is PageView ||
      _isType(widget, _scrollTypes);
}
