package com.example.herbascan

/**
 * Modelo de respuesta del servidor Python.
 * Los campos deben coincidir exactamente con las claves JSON que devuelve app.py
 */
data class PlantaResponse(
    val nombre: String,
    val propiedades: String,
    val preparacion: String,
    val confianza: Float,           // Porcentaje de certeza del SVM (0-100)
    val clase_detectada: String     // Nombre interno de la clase (ej: "bugambilia")
)
