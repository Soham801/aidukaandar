/// Units spoken at the counter and their exact integer conversions.
///
/// Quantities are carried as thousandths of the spoken unit (`qtyMilli`), so a
/// model returning 2.5 kg becomes 2500 and never touches a float.
enum Unit { kg, g, litre, ml, piece, packet, dozen, bundle }

enum UnitDimension { mass, volume, count }

extension UnitInfo on Unit {
  UnitDimension get dimension => switch (this) {
        Unit.kg || Unit.g => UnitDimension.mass,
        Unit.litre || Unit.ml => UnitDimension.volume,
        Unit.piece || Unit.packet || Unit.dozen || Unit.bundle =>
          UnitDimension.count,
      };

  /// How many base units one of this unit contains.
  ///
  /// Base units are grams, millilitres and pieces. 1 kg = 1000 g,
  /// 1 litre = 1000 ml, 1 dozen = 12 pieces.
  int get baseUnitsPerUnit => switch (this) {
        Unit.kg || Unit.litre => 1000,
        Unit.g ||
        Unit.ml ||
        Unit.piece ||
        Unit.packet ||
        Unit.bundle =>
          1,
        Unit.dozen => 12,
      };

  /// Pack counts have no meaning without the item's pack size.
  bool get isPack => this == Unit.packet || this == Unit.bundle;
}

Unit unitByName(String name) => Unit.values.firstWhere(
      (unit) => unit.name == name,
      orElse: () => throw ArgumentError.value(name, 'name', 'unknown unit'),
    );
