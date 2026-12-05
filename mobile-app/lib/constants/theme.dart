import 'package:flutter/material.dart';

class MedAITheme {
  static const Color primary = Color(0xFF0284C7); // Clinical Cyan-Blue
  static const Color primaryDark = Color(0xFF0369A1);
  static const Color accent = Color(0xFF0D9488); // Teal
  static const Color darkBg = Color(0xFF0B132B);
  static const Color cardDark = Color(0xFF1C2541);
  static const Color surfaceLight = Color(0xFFF8FAFC);
  static const Color danger = Color(0xFFEF4444);
  static const Color warning = Color(0xFFF59E0B);
  static const Color success = Color(0xFF10B981);

  static ThemeData get darkTheme {
    return ThemeData(
      brightness: Brightness.dark,
      primaryColor: primary,
      scaffoldBackgroundColor: darkBg,
      cardColor: cardDark,
      colorScheme: const ColorScheme.dark(
        primary: primary,
        secondary: accent,
        surface: cardDark,
        background: darkBg,
        error: danger,
      ),
      appBarTheme: const AppBarTheme(
        backgroundColor: cardDark,
        elevation: 0,
        centerTitle: true,
        titleTextStyle: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.white),
      ),
      fontFamily: 'Roboto',
    );
  }
}
