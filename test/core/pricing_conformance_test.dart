import 'dart:convert';
import 'dart:io';

import 'package:aidukaandar/core/pricing.dart';
import 'package:aidukaandar/core/units.dart';
import 'package:flutter_test/flutter_test.dart';

/// One fixture file keeps the Dart engine and every future runtime honest.
void main() {
  final fixture = jsonDecode(
    File('contracts/pricing_cases.json').readAsStringSync(),
  ) as Map<String, dynamic>;

  test('every single-line pricing case matches', () {
    final cases = fixture['cases'] as List<dynamic>;
    expect(cases, isNotEmpty);

    for (final raw in cases) {
      final c = raw as Map<String, dynamic>;
      final priced = priceLine(_line(c));
      expect(
        priced.lineTotal.paise,
        c['expectedLinePaise'],
        reason: 'line total for ${c['id']}',
      );
      expect(
        priced.mrpWarning,
        c['expectedWarning'],
        reason: 'MRP warning for ${c['id']}',
      );
    }
  });

  test('every bill case matches', () {
    final bills = fixture['bills'] as List<dynamic>;
    expect(bills, isNotEmpty);

    for (final raw in bills) {
      final b = raw as Map<String, dynamic>;
      final lines = (b['lines'] as List<dynamic>)
          .map((line) => _line(line as Map<String, dynamic>))
          .toList();
      final bill = priceBill(lines);
      expect(
        bill.total.paise,
        b['expectedTotalPaise'],
        reason: 'bill total for ${b['id']}',
      );
      expect(
        bill.hasMrpWarning,
        b['expectedWarning'],
        reason: 'bill warning for ${b['id']}',
      );
    }
  });
}

PriceLine _line(Map<String, dynamic> c) => PriceLine(
      mode: _mode(c['mode'] as String),
      unitPricePaise: c['unitPricePaise'] as int,
      rateUnit: unitByName(c['rateUnit'] as String),
      qtyMilli: c['qtyMilli'] as int,
      qtyUnit: unitByName(c['qtyUnit'] as String),
      mrpPaise: c['mrpPaise'] as int?,
    );

PricingMode _mode(String name) => switch (name) {
      'loose_rate' => PricingMode.looseRate,
      'packed_mrp' => PricingMode.packedMrp,
      'packed_shop_price' => PricingMode.packedShopPrice,
      _ => throw ArgumentError.value(name, 'mode', 'unknown pricing mode'),
    };
