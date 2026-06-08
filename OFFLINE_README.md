# HerbaScan — Guía de compilación offline

## ¿Qué cambió?

La aplicación ahora funciona **completamente offline**, sin necesitar el servidor Python (`app.py`) corriendo en la computadora.

| Antes | Ahora |
|-------|-------|
| Android → HTTP → Flask (PC) → SVM → JSON | Android → ONNX Runtime (dispositivo) → resultado |
| Requiere PC encendida y conectada | Funciona sin PC, sin internet |
| Retrofit + OkHttp para la conexión | PlantClassifier.kt con ONNX + OpenCV |

---

## Pasos para compilar (una sola vez)

### 1. Convertir el modelo a ONNX

Desde la carpeta `HerbaScan_Backend/`, ejecuta:

```bash
pip install skl2onnx onnx
python convert_to_onnx.py
```

Esto genera `modelo_herbascan.onnx`.

### 2. Copiar el modelo al proyecto Android

```
modelo_herbascan.onnx  →  app/src/main/assets/modelo_herbascan.onnx
```

> El archivo `plantas_info.json` ya está en `assets/` — no necesitas moverlo.

### 3. Compilar desde Android Studio

- Abre el proyecto en Android Studio
- Haz **Build → Clean Project** y luego **Build → Rebuild Project**
- Gradle descargará automáticamente:
  - `com.microsoft.onnxruntime:onnxruntime-android:1.17.3`
  - `org.opencv:opencv:4.10.0`
  - `org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3`
- Genera el APK con **Build → Generate Signed APK** (o instala directo con **Run**)

---

## Arquitectura del nuevo flujo

```
┌─────────────────────────────────────────────┐
│                  Android App                │
│                                             │
│  [Cámara / Galería]                         │
│         │                                   │
│         ▼                                   │
│  PlantClassifier.kt                         │
│  ┌─────────────────────────────────────┐    │
│  │  1. Bitmap → BGR Mat (OpenCV)       │    │
│  │  2. HOG (1764 features)             │    │
│  │  3. Histograma HSV (96 features)    │    │
│  │  4. Vector: 1860 floats             │    │
│  │  5. ONNX Runtime → SVM predict      │    │
│  │  6. Clase + confianza               │    │
│  └─────────────────────────────────────┘    │
│         │                                   │
│         ▼                                   │
│  Nombre + Propiedades + Preparación         │
└─────────────────────────────────────────────┘
```

---

## Nota sobre precisión del modelo

El extractor de características en Kotlin (OpenCV HOGDescriptor) replica el de Python (skimage HOG) con parámetros idénticos. Si notas diferencias de precisión, puedes reentrenar el modelo usando `convert_to_onnx.py` que detecta automáticamente estas diferencias y ajusta el pipeline.

Para mayor compatibilidad, puedes modificar `train_model.py` para usar `cv2.HOGDescriptor` en vez de `skimage.feature.hog`, y el modelo entrenado así será 100% idéntico a lo que ejecuta el celular.

---

## Archivos modificados

| Archivo | Cambio |
|---------|--------|
| `app/build.gradle.kts` | Agregadas dependencias ONNX, OpenCV, Coroutines |
| `app/src/main/java/.../MainActivity.kt` | Reemplazado Retrofit por `PlantClassifier` |
| `app/src/main/java/.../PlantClassifier.kt` | **Nuevo** — motor de inferencia local |
| `app/src/main/assets/plantas_info.json` | **Nuevo** — info de plantas para la app |
| `app/src/main/AndroidManifest.xml` | Eliminado INTERNET, agregado READ_MEDIA_IMAGES |
| `app/src/main/res/layout/activity_main.xml` | Agregado ProgressBar |
| `HerbaScan_Backend/convert_to_onnx.py` | **Nuevo** — convierte pkl → onnx |
