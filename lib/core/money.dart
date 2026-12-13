/// Integer-paise money.
///
/// Floating point is forbidden on money paths: every amount in the app is a
/// whole number of paise, and every division rounds half-up away from zero.
class Money implements Comparable<Money> {
  const Money(this.paise);

  final int paise;

  static const Money zero = Money(0);

  Money operator +(Money other) => Money(paise + other.paise);

  Money operator -(Money other) => Money(paise - other.paise);

  Money operator -() => Money(-paise);

  bool operator <(Money other) => paise < other.paise;

  bool operator >(Money other) => paise > other.paise;

  /// Multiplies by a rational factor, rounding half-up once.
  Money scaled(int numerator, int denominator) =>
      Money(roundHalfUp(paise * numerator, denominator));

  /// Half-up rounding, away from zero on a tie.
  static int roundHalfUp(int numerator, int denominator) {
    if (denominator <= 0) {
      throw ArgumentError.value(denominator, 'denominator', 'must be positive');
    }
    final sign = numerator < 0 ? -1 : 1;
    final magnitude = numerator.abs();
    return sign * ((magnitude + denominator ~/ 2) ~/ denominator);
  }

  /// Rupee display built with integer arithmetic only.
  String get display {
    final sign = paise < 0 ? '-' : '';
    final magnitude = paise.abs();
    final rupees = magnitude ~/ 100;
    final rest = (magnitude % 100).toString().padLeft(2, '0');
    return '$sign\u20b9$rupees.$rest';
  }

  @override
  int compareTo(Money other) => paise.compareTo(other.paise);

  @override
  bool operator ==(Object other) => other is Money && other.paise == paise;

  @override
  int get hashCode => paise.hashCode;

  @override
  String toString() => 'Money($paise)';
}
