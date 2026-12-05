// ignore_for_file: deprecated_member_use

import 'package:flutter/material.dart' as m;
import 'package:flutter/widgets.dart' hide Icon;
import 'package:flutter_svg/flutter_svg.dart';

import 'app_settings.dart';

/// Une icône de la bibliothèque H : fichier `assets/h_icons/h_<id>.svg`.
///
/// Pour AJOUTER une icône : copier le SVG dans `assets/h_icons/`, ajouter une ligne dans
/// [HIcons.specs], puis (si elle remplace une icône Material) une ligne `a(...)` dans `HIcons._build()`.
class HIconSpec {
  const HIconSpec(this.id, this.label, {this.scale = 1.0});

  /// Identifiant = nom du fichier sans `h_` ni `.svg` (ex. `home`).
  final String id;

  /// Nom lisible (galerie, accessibilité).
  final String label;

  /// Correction optique propre à l'icône (1.0 = normal, 0.9 = un peu plus petite).
  final double scale;

  String get asset => '${HIcons.dir}h_$id.svg';
}

/// Bibliothèque d'icônes personnalisées de Hans (`assets/h_icons/`, SVG « plein cadre » : le tracé
/// touche les quatre bords de son `viewBox`).
///
/// Le widget [Icon] de ce fichier remplace celui de Flutter dans les fichiers qui l'importent
/// (avec `hide Icon` sur les imports flutter). Réglage « Icônes H » coupé, ou coupé à distance
/// (Firestore `config/branding` › `features.h_icons` = false) : il dessine l'icône Material d'origine.
/// Sinon, chaque icône Material qui a une correspondance dans [HIcons.map] devient l'icône H.
class HIcons {
  HIcons._();

  static const String dir = 'assets/h_icons/';

  /// Part du carré occupée par l'icône (les SVG sont plein cadre, les icônes Material gardent une marge).
  /// Un seul réglage pour redimensionner toute la bibliothèque.
  static const double fill = 0.86;

  static const List<HIconSpec> specs = [
    HIconSpec('home', 'Accueil'),
    HIconSpec('search', 'Recherche'),
    HIconSpec('like', 'Favori'),
    HIconSpec('settings', 'Réglages'),
    HIconSpec('mail', 'Courrier'),
    HIconSpec('sun', 'Soleil'),
    HIconSpec('luna', 'Lune'),
    HIconSpec('book', 'Livre'),
    HIconSpec('note', 'Note'),
    HIconSpec('human', 'Personne'),
    HIconSpec('win', 'Trophée'),
    HIconSpec('start', 'Étoile'),
    HIconSpec('push', 'Notification'),
    HIconSpec('down', 'Télécharger'),
    HIconSpec('store', 'Boutique'),
    HIconSpec('world', 'Monde'),
    HIconSpec('color', 'Couleurs'),
    HIconSpec('more', 'Plus'),
  ];

  static final Map<String, HIconSpec> byId = {for (final s in specs) s.id: s};

  /// Correspondances icône Material (par code) → icône H (+ quarts de tour).
  static final Map<int, HIconEntry> map = _build();

  static HIconEntry? lookup(IconData data) {
    if (data.fontFamily != 'MaterialIcons') return null;
    return map[data.codePoint];
  }

  static Color? _tint(BuildContext context, Color? color) {
    final theme = IconTheme.of(context);
    Color? c = color ?? theme.color;
    final double op = theme.opacity ?? 1.0;
    if (c != null && op != 1.0) c = c.withValues(alpha: c.a * op);
    return c;
  }

  /// Dessine un SVG de la bibliothèque dans un carré [size] x [size], centré, à la taille optique [fill].
  static Widget draw(
    String asset,
    double size, {
    Color? color,
    int quarterTurns = 0,
    double scale = 1.0,
    String? semanticLabel,
  }) {
    final double inner = size * fill * scale;
    Widget w = SvgPicture.asset(
      asset,
      width: inner,
      height: inner,
      fit: BoxFit.contain,
      colorFilter: color == null ? null : ColorFilter.mode(color, BlendMode.srcIn),
      semanticsLabel: semanticLabel,
    );
    if (quarterTurns != 0) w = RotatedBox(quarterTurns: quarterTurns, child: w);
    return SizedBox(width: size, height: size, child: Center(child: w));
  }

  static Map<int, HIconEntry> _build() {
    final r = <int, HIconEntry>{};
    void a(IconData i, String id, [int turns = 0]) {
      final spec = byId[id];
      if (spec != null) r[i.codePoint] = HIconEntry(spec.asset, turns, spec.scale);
    }

    // HOME
    a(m.Icons.home_rounded, 'home');
    a(m.Icons.home_filled, 'home');
    // SEARCH
    a(m.Icons.search_rounded, 'search');
    // LIKE
    a(m.Icons.favorite_rounded, 'like');
    a(m.Icons.favorite, 'like');
    a(m.Icons.favorite_border, 'like');
    a(m.Icons.favorite_border_rounded, 'like');
    // SETTINGS
    a(m.Icons.settings_rounded, 'settings');
    // MAIL
    a(m.Icons.email_rounded, 'mail');
    // SUN / LUNA
    a(m.Icons.light_mode_rounded, 'sun');
    a(m.Icons.dark_mode_rounded, 'luna');
    // BOOK
    a(m.Icons.menu_book_rounded, 'book');
    a(m.Icons.menu_book, 'book');
    a(m.Icons.book_outlined, 'book');
    a(m.Icons.auto_stories_rounded, 'book');
    // NOTE
    a(m.Icons.note_alt_rounded, 'note');
    a(m.Icons.edit_note_rounded, 'note');
    a(m.Icons.note_add_rounded, 'note');
    // HUMAN
    a(m.Icons.people_alt_rounded, 'human');
    a(m.Icons.person_outline, 'human');
    a(m.Icons.person, 'human');
    // WIN
    a(m.Icons.emoji_events_rounded, 'win');
    // START (étoile)
    a(m.Icons.star_rounded, 'start');
    a(m.Icons.star_rate_rounded, 'start');
    // PUSH (cloche)
    a(m.Icons.notifications_none_rounded, 'push');
    a(m.Icons.notifications_active_rounded, 'push');
    // DOWN (télécharger / importer)
    a(m.Icons.file_download_rounded, 'down');
    a(m.Icons.download_rounded, 'down');
    // STORE
    a(m.Icons.store_rounded, 'store');
    a(m.Icons.shop_rounded, 'store');
    // WORLD
    a(m.Icons.language_rounded, 'world');
    a(m.Icons.public, 'world');
    // COLOR
    a(m.Icons.palette_rounded, 'color');
    a(m.Icons.palette_outlined, 'color');
    a(m.Icons.color_lens_rounded, 'color');
    // MORE (chevron « ^ ») : vers le haut tel quel, vers le bas tourné de 180°
    a(m.Icons.keyboard_arrow_up, 'more');
    a(m.Icons.keyboard_arrow_up_rounded, 'more');
    a(m.Icons.keyboard_arrow_down, 'more', 2);
    a(m.Icons.keyboard_arrow_down_rounded, 'more', 2);
    return r;
  }
}

class HIconEntry {
  const HIconEntry(this.asset, this.quarterTurns, this.scale);

  final String asset;
  final int quarterTurns;
  final double scale;
}

/// Dessine directement une icône de la bibliothèque, quel que soit le réglage « Icônes H ».
/// Exemple : `HIcon('home', size: 28, color: Colors.white)`.
class HIcon extends StatelessWidget {
  const HIcon(this.id, {super.key, this.size, this.color, this.quarterTurns = 0});

  final String id;
  final double? size;
  final Color? color;
  final int quarterTurns;

  @override
  Widget build(BuildContext context) {
    final double s = size ?? IconTheme.of(context).size ?? 24.0;
    final spec = HIcons.byId[id];
    if (spec == null) return SizedBox(width: s, height: s);
    return HIcons.draw(
      spec.asset,
      s,
      color: HIcons._tint(context, color),
      quarterTurns: quarterTurns,
      scale: spec.scale,
      semanticLabel: spec.label,
    );
  }
}

/// Remplace `Icon` de Flutter : mêmes paramètres, même rendu quand « Icônes H » est coupé.
class Icon extends StatelessWidget {
  const Icon(
    this.icon, {
    super.key,
    this.size,
    this.fill,
    this.weight,
    this.grade,
    this.opticalSize,
    this.color,
    this.shadows,
    this.semanticLabel,
    this.textDirection,
    this.applyTextScaling,
    this.blendMode,
  });

  final IconData? icon;
  final double? size;
  final double? fill;
  final double? weight;
  final double? grade;
  final double? opticalSize;
  final Color? color;
  final List<Shadow>? shadows;
  final String? semanticLabel;
  final TextDirection? textDirection;
  final bool? applyTextScaling;
  final BlendMode? blendMode;

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: Listenable.merge([AppSettings.useHIcons, AppSettings.featureHIcons]),
      builder: (context, _) {
        final data = icon;
        final bool on = AppSettings.useHIcons.value && AppSettings.featureHIcons.value;
        final entry = (on && data != null) ? HIcons.lookup(data) : null;
        if (entry == null) return _material();

        final double s = size ?? IconTheme.of(context).size ?? 24.0;
        return HIcons.draw(
          entry.asset,
          s,
          color: HIcons._tint(context, color),
          quarterTurns: entry.quarterTurns,
          scale: entry.scale,
          semanticLabel: semanticLabel,
        );
      },
    );
  }

  Widget _material() => m.Icon(
        icon,
        size: size,
        fill: fill,
        weight: weight,
        grade: grade,
        opticalSize: opticalSize,
        color: color,
        shadows: shadows,
        semanticLabel: semanticLabel,
        textDirection: textDirection,
        applyTextScaling: applyTextScaling,
        blendMode: blendMode,
      );
}
