import 'package:aidukaandar/core/money.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('roundHalfUp', () {
    test('rounds a tie away from zero', () {
      expect(Money.roundHalfUp(5, 10), 1);
      expect(Money.roundHalfUp(-5, 10), -1);
    });

    test('rounds below and above the tie', () {
      expect(Money.roundHalfUp(4, 10), 0);
      expect(Money.roundHalfUp(6, 10), 1);
      expect(Money.roundHalfUp(499, 1000), 0);
      expect(Money.roundHalfUp(500, 1000), 1);
      expect(Money.roundHalfUp(501, 1000), 1);
    });

    test('rejects a non-positive denominator', () {
      expect(() => Money.roundHalfUp(1, 0), throwsArgumentError);
      expect(() => Money.roundHalfUp(1, -2), throwsArgumentError);
    });
  });

  test('adds, subtracts and negates without floating point', () {
    expect((const Money(1250) + const Money(750)).paise, 2000);
    expect((const Money(1250) - const Money(750)).paise, 500);
    expect((-const Money(750)).paise, -750);
    expect(const Money(500) < const Money(501), isTrue);
    expect(const Money(500), const Money(500));
  });

  test('scales by a rational factor', () {
    expect(const Money(100).scaled(1, 3).paise, 33);
    expect(const Money(100).scaled(2, 3).paise, 67);
    expect(const Money(-100).scaled(1, 3).paise, -33);
  });

  test('displays paise as rupees with integer arithmetic', () {
    expect(const Money(12345).display, '\u20b9123.45');
    expect(const Money(5).display, '\u20b90.05');
    expect(const Money(0).display, '\u20b90.00');
    expect(const Money(-5).display, '-\u20b90.05');
  });
}
