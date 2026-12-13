import 'package:aidukaandar/core/money.dart';
import 'package:aidukaandar/core/pricing.dart';
import 'package:aidukaandar/core/units.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  PriceLine setSugar() => const PriceLine(
        mode: PricingMode.looseRate,
        unitPricePaise: 5000,
        rateUnit: Unit.kg,
        qtyMilli: 2000,
        qtyUnit: Unit.kg,
      );

  test('prices a loose line from a shop rate', () {
    final priced = priceLine(setSugar());
    expect(priced.lineTotal, const Money(10000));
    expect(priced.mrpWarning, isFalse);
  });

  test('converts grams to kilograms', () {
    final priced = priceLine(const PriceLine(
      mode: PricingMode.looseRate,
      unitPricePaise: 5000,
      rateUnit: Unit.kg,
      qtyMilli: 250000,
      qtyUnit: Unit.g,
    ));
    expect(priced.lineTotal, const Money(1250));
  });

  test('warns only when a packed item is priced above MRP', () {
    const atMrp = PriceLine(
      mode: PricingMode.packedMrp,
      unitPricePaise: 2000,
      rateUnit: Unit.packet,
      qtyMilli: 1000,
      qtyUnit: Unit.packet,
      mrpPaise: 2000,
    );
    const aboveMrp = PriceLine(
      mode: PricingMode.packedMrp,
      unitPricePaise: 2200,
      rateUnit: Unit.packet,
      qtyMilli: 1000,
      qtyUnit: Unit.packet,
      mrpPaise: 2000,
    );
    expect(priceLine(atMrp).mrpWarning, isFalse);
    expect(priceLine(aboveMrp).mrpWarning, isTrue);
  });

  test('never warns for a loose line even when an MRP is present', () {
    const looseWithMrp = PriceLine(
      mode: PricingMode.looseRate,
      unitPricePaise: 6000,
      rateUnit: Unit.kg,
      qtyMilli: 1000,
      qtyUnit: Unit.kg,
      mrpPaise: 5000,
    );
    expect(priceLine(looseWithMrp).mrpWarning, isFalse);
  });

  test('allows packed_shop_price without an MRP', () {
    const noMrp = PriceLine(
      mode: PricingMode.packedShopPrice,
      unitPricePaise: 1800,
      rateUnit: Unit.packet,
      qtyMilli: 1000,
      qtyUnit: Unit.packet,
    );
    final priced = priceLine(noMrp);
    expect(priced.lineTotal, const Money(1800));
    expect(priced.mrpWarning, isFalse);
  });

  test('rejects a non-positive quantity', () {
    const zero = PriceLine(
      mode: PricingMode.looseRate,
      unitPricePaise: 5000,
      rateUnit: Unit.kg,
      qtyMilli: 0,
      qtyUnit: Unit.kg,
    );
    expect(() => priceLine(zero), throwsArgumentError);
  });

  test('rejects mismatched dimensions', () {
    const wrong = PriceLine(
      mode: PricingMode.looseRate,
      unitPricePaise: 5000,
      rateUnit: Unit.kg,
      qtyMilli: 1000,
      qtyUnit: Unit.litre,
    );
    expect(() => priceLine(wrong), throwsArgumentError);
  });

  test('refuses pack-to-piece conversion without a pack size', () {
    const perPiece = PriceLine(
      mode: PricingMode.looseRate,
      unitPricePaise: 500,
      rateUnit: Unit.piece,
      qtyMilli: 1000,
      qtyUnit: Unit.packet,
    );
    const perPacket = PriceLine(
      mode: PricingMode.packedMrp,
      unitPricePaise: 2000,
      rateUnit: Unit.packet,
      qtyMilli: 1000,
      qtyUnit: Unit.piece,
      mrpPaise: 2000,
    );
    expect(() => priceLine(perPiece), throwsArgumentError);
    expect(() => priceLine(perPacket), throwsArgumentError);
  });

  test('requires an MRP for packed_mrp', () {
    const missing = PriceLine(
      mode: PricingMode.packedMrp,
      unitPricePaise: 2000,
      rateUnit: Unit.packet,
      qtyMilli: 1000,
      qtyUnit: Unit.packet,
    );
    expect(() => priceLine(missing), throwsArgumentError);
  });

  test('sums a bill and refuses an empty one', () {
    final bill = priceBill([
      setSugar(),
      const PriceLine(
        mode: PricingMode.packedMrp,
        unitPricePaise: 2000,
        rateUnit: Unit.packet,
        qtyMilli: 3000,
        qtyUnit: Unit.packet,
        mrpPaise: 2000,
      ),
    ]);
    expect(bill.total, const Money(16000));
    expect(bill.lines, hasLength(2));
    expect(() => priceBill(const []), throwsArgumentError);
  });
}
