import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart' as m;
import 'package:flutter/painting.dart';
import 'package:flutter/widgets.dart' hide Icon;
import 'package:flutter_svg/flutter_svg.dart';

import 'app_settings.dart';

/// Icônes personnalisées de Hans (bibliothèque `assets/h_icons/`, 18 SVG).
///
/// EXPÉRIMENTATION : ce fichier définit un widget [Icon] qui remplace celui de Flutter dans
/// les fichiers qui l'importent (avec `hide Icon` sur les imports flutter). Quand le réglage
/// « Icônes H » est coupé (par défaut), il dessine exactement l'icône Material d'origine.
/// Quand il est activé, chaque icône Material qui a une correspondance dans [HIcons.map]
/// est remplacée par le SVG de Hans, à la même taille et dans la même couleur.
/// Les icônes sans correspondance restent des icônes Material.
class HIcons {
  HIcons._();

  static const String _dir = 'assets/h_icons/';

  /// Correspondances icône Material (par code) → fichier SVG de Hans (+ quarts de tour).
  static final Map<int, HIconEntry> map = _build();

  static HIconEntry? lookup(IconData data) {
    if (data.fontFamily != 'MaterialIcons') return null;
    return map[data.codePoint];
  }

  static Map<int, HIconEntry> _build() {
    final r = <int, HIconEntry>{};
    void a(IconData i, String file, [int turns = 0]) => r[i.codePoint] = HIconEntry('$_dir$file.svg', turns);

    // HOME
    a(m.Icons.home_rounded, 'h_home');
    a(m.Icons.home_filled, 'h_home');
    // SEARCH
    a(m.Icons.search_rounded, 'h_search');
    // LIKE
    a(m.Icons.favorite_rounded, 'h_like');
    a(m.Icons.favorite, 'h_like');
    a(m.Icons.favorite_border, 'h_like');
    a(m.Icons.favorite_border_rounded, 'h_like');
    // SETTINGS
    a(m.Icons.settings_rounded, 'h_settings');
    // MAIL
    a(m.Icons.email_rounded, 'h_mail');
    // SUN / LUNA
    a(m.Icons.light_mode_rounded, 'h_sun');
    a(m.Icons.dark_mode_rounded, 'h_luna');
    // BOOK
    a(m.Icons.menu_book_rounded, 'h_book');
    a(m.Icons.menu_book, 'h_book');
    a(m.Icons.book_outlined, 'h_book');
    a(m.Icons.auto_stories_rounded, 'h_book');
    // NOTE
    a(m.Icons.note_alt_rounded, 'h_note');
    a(m.Icons.edit_note_rounded, 'h_note');
    a(m.Icons.note_add_rounded, 'h_note');
    // HUMAN
    a(m.Icons.people_alt_rounded, 'h_human');
    a(m.Icons.person_outline, 'h_human');
    a(m.Icons.person, 'h_human');
    // WIN
    a(m.Icons.emoji_events_rounded, 'h_win');
    // START (étoile)
    a(m.Icons.star_rounded, 'h_start');
    a(m.Icons.star_rate_rounded, 'h_start');
    // PUSH (cloche)
    a(m.Icons.notifications_none_rounded, 'h_push');
    a(m.Icons.notifications_active_rounded, 'h_push');
    // DOWN (télécharger / importer)
    a(m.Icons.file_download_rounded, 'h_down');
    a(m.Icons.download_rounded, 'h_down');
    // STORE
    a(m.Icons.store_rounded, 'h_store');
    a(m.Icons.shop_rounded, 'h_store');
    // WORLD
    a(m.Icons.language_rounded, 'h_world');
    a(m.Icons.public, 'h_world');
    // COLOR
    a(m.Icons.palette_rounded, 'h_color');
    a(m.Icons.palette_outlined, 'h_color');
    a(m.Icons.color_lens_rounded, 'h_color');
    // MORE (chevron « ^ ») : vers le haut tel quel, vers le bas tourné de 180°
    a(m.Icons.keyboard_arrow_up, 'h_more');
    a(m.Icons.keyboard_arrow_up_rounded, 'h_more');
    a(m.Icons.keyboard_arrow_down, 'h_more', 2);
    a(m.Icons.keyboard_arrow_down_rounded, 'h_more', 2);
    return r;
  }
}

class HIconEntry {
  final String asset;
  final int quarterTurns;
  const HIconEntry(this.asset, this.quarterTurns);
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
    this.fontVariations,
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
  final List<FontVariation>? fontVariations;

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<bool>(
      valueListenable: AppSettings.useHIcons,
      builder: (context, on, _) {
        final data = icon;
        final entry = (on && data != null) ? HIcons.lookup(data) : null;
        if (entry == null) return _material();

        final theme = IconTheme.of(context);
        final double s = size ?? theme.size ?? 24.0;
        Color? c = color ?? theme.color;
        final double op = theme.opacity ?? 1.0;
        if (c != null && op != 1.0) c = c.withValues(alpha: c.a * op);

        Widget w = SvgPicture.asset(
          entry.asset,
          width: s,
          height: s,
          fit: BoxFit.contain,
          colorFilter: c == null ? null : ColorFilter.mode(c, BlendMode.srcIn),
          semanticsLabel: semanticLabel,
        );
        if (entry.quarterTurns != 0) w = RotatedBox(quarterTurns: entry.quarterTurns, child: w);
        return SizedBox(width: s, height: s, child: w);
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
        fontVariations: fontVariations,
      );
}
