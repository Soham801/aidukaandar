import 'money.dart';
import 'units.dart';

/// How an item is priced in the shop's book.
enum PricingMode { looseRate, packedMrp, packedShopPrice }

/// One bill line before pricing.
class PriceLine {
  const PriceLine({
    required this.mode,
    required this.unitPricePaise,
    required this.rateUnit,
    required this.qtyMilli,
    required this.qtyUnit,
    this.mrpPaise,
  });

  final PricingMode mode;

  /// Price in paise for one [rateUnit].
  final int unitPricePaise;
  final Unit rateUnit;

  /// Thousandths of [qtyUnit]: 2 kg = 2000, 250 g = 250000.
  final int qtyMilli;
  final Unit qtyUnit;

  /// Printed MRP in paise; required for [PricingMode.packedMrp].
  final int? mrpPaise;
}

class PricedLine {
  const PricedLine({required this.lineTotal, required this.mrpWarning});

  final Money lineTotal;
  final bool mrpWarning;
}

class Bill {
  const Bill({
    required this.lines,
    required this.total,
    required this.hasMrpWarning,
  });

  final List<PricedLine> lines;
  final Money total;
  final bool hasMrpWarning;
}

/// Prices one line in integer paise, rounding half-up exactly once.
///
/// Throws when the dimensions disagree (kg against litre), when the quantity is
/// not positive, or when a packed-MRP line has no MRP. Pack-to-weight
/// conversion needs the item's pack size and lands with the price book.
PricedLine priceLine(PriceLine line) {
  if (line.qtyMilli <= 0) {
    throw ArgumentError.value(line.qtyMilli, 'qtyMilli', 'must be positive');
  }
  if (line.unitPricePaise < 0) {
    throw ArgumentError.value(
      line.unitPricePaise,
      'unitPricePaise',
      'must not be negative',
    );
  }
  if (line.rateUnit.dimension != line.qtyUnit.dimension) {
    throw ArgumentError(
      'cannot convert ${line.qtyUnit.name} to ${line.rateUnit.name}',
    );
  }
  if (line.rateUnit != line.qtyUnit &&
      (line.rateUnit.isPack || line.qtyUnit.isPack)) {
    throw ArgumentError(
      'converting ${line.qtyUnit.name} to ${line.rateUnit.name} '
      'requires the item pack size',
    );
  }
  if (line.mode == PricingMode.packedMrp && line.mrpPaise == null) {
    throw ArgumentError('packed_mrp requires mrpPaise');
  }

  final numerator =
      line.unitPricePaise * line.qtyMilli * line.qtyUnit.baseUnitsPerUnit;
  final denominator = 1000 * line.rateUnit.baseUnitsPerUnit;
  final total = Money(Money.roundHalfUp(numerator, denominator));

  final mrp = line.mrpPaise;
  final mrpWarning =
      line.mode != PricingMode.looseRate && mrp != null && line.unitPricePaise > mrp;

  return PricedLine(lineTotal: total, mrpWarning: mrpWarning);
}

/// Prices a whole bill. v1 has no GST, discount or round-off, so the total is
/// the sum of the line totals.
Bill priceBill(List<PriceLine> lines) {
  if (lines.isEmpty) {
    throw ArgumentError('a bill needs at least one line');
  }
  final priced = [for (final line in lines) priceLine(line)];
  final total = priced.fold(Money.zero, (sum, line) => sum + line.lineTotal);
  return Bill(
    lines: priced,
    total: total,
    hasMrpWarning: priced.any((line) => line.mrpWarning),
  );
}
