// ignore_for_file: deprecated_member_use

import 'package:flutter/material.dart';

import 'package:h_bible/config/h_icons.dart' show HIcon, HIconSpec, HIcons;

/// Galerie de la bibliothèque d'icônes H : toutes les icônes, leur nom, leur fichier, à 4 tailles.
/// Accessible depuis Paramètres › Apparence (visible tant que `features.h_icons` n'est pas coupé à distance).
class HIconsGalleryScreen extends StatelessWidget {
  const HIconsGalleryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(title: const Text('Bibliothèque d’icônes H')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          Text(
            '${HIcons.specs.length} icônes dessinées à la main · tailles 16, 24, 32 et 48',
            style: TextStyle(color: scheme.onSurface.withValues(alpha: 0.7)),
          ),
          const SizedBox(height: 16),
          for (final spec in HIcons.specs) _IconCard(spec: spec),
        ],
      ),
    );
  }
}

class _IconCard extends StatelessWidget {
  const _IconCard({required this.spec});

  final HIconSpec spec;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: scheme.onSurface.withValues(alpha: 0.06),
        borderRadius: BorderRadius.circular(18),
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  spec.label,
                  style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
                ),
                const SizedBox(height: 2),
                Text(
                  'h_${spec.id}.svg',
                  style: TextStyle(fontSize: 12, color: scheme.onSurface.withValues(alpha: 0.6)),
                ),
              ],
            ),
          ),
          for (final s in const [16.0, 24.0, 32.0, 48.0])
            Padding(
              padding: const EdgeInsets.only(left: 12),
              child: IconTheme(
                data: IconThemeData(color: scheme.onSurface),
                child: HIcon(spec.id, size: s),
              ),
            ),
        ],
      ),
    );
  }
}
