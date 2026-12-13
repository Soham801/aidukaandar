import 'package:flutter/material.dart';

void main() => runApp(const AIDukaandarApp());

class AIDukaandarApp extends StatelessWidget {
  const AIDukaandarApp({super.key});

  @override
  Widget build(BuildContext context) {
    return const MaterialApp(
      title: 'AI Dukaandar',
      home: Scaffold(
        body: Center(child: Text('Bolo, bill ban jayega.')),
      ),
    );
  }
}
