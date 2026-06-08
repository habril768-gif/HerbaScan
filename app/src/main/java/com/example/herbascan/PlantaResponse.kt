package com.example.herbascan

data class PlantaResponse(
    val nombre: String,
    val propiedades: String,
    val preparacion: String,
    val confianza: Float,
    val clase_detectada: String
)