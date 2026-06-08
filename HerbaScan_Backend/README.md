# 🌿 HerbaScan — Guía de Implementación SVM

## Arquitectura del Sistema

```
┌─────────────────────────┐        HTTP POST        ┌──────────────────────────┐
│   App Android (Kotlin)  │  ──── imagen ────────►  │  Servidor Python (Flask) │
│                         │                          │                          │
│  • Cámara / Galería     │  ◄── JSON respuesta ──  │  • SVM (scikit-learn)    │
│  • Retrofit             │                          │  • HOG + Color Histogram │
│  • MainActivity.kt      │                          │  • app.py                │
└─────────────────────────┘                          └──────────────────────────┘
```

---

## PASO 1 — Preparar el dataset de imágenes

Crea esta estructura de carpetas dentro de `HerbaScan_Backend/`:

```
dataset/
├── bugambilia/
│   ├── foto1.jpg
│   ├── foto2.jpg
│   └── ...  (mínimo 50 imágenes por planta)
├── manzanilla/
│   └── ...
├── hierbabuena/
│   └── ...
├── romero/
│   └── ...
└── aloe_vera/
    └── ...
```

> **Consejo:** Entre más imágenes, mejor. Usa fotos con diferentes ángulos,
> iluminaciones y fondos. Busca imágenes en Google, iNaturalist o tómalas tú mismo.

---

## PASO 2 — Instalar dependencias de Python

```bash
# Desde la carpeta HerbaScan_Backend/
pip install -r requirements.txt
```

---

## PASO 3 — Entrenar el modelo SVM

```bash
python train_model.py
```

Esto:
1. Lee todas las imágenes del `dataset/`
2. Extrae características HOG + histograma de color
3. Entrena el SVM con búsqueda de hiperparámetros
4. Muestra la precisión y el reporte por clase
5. Guarda el modelo en `modelo_svm.pkl`

**Ejemplo de salida esperada:**
```
📂 Cargando dataset...
  [bugambilia]    → 80 imágenes
  [manzanilla]    → 75 imágenes
  [hierbabuena]   → 90 imágenes
  [romero]        → 65 imágenes
  [aloe_vera]     → 70 imágenes

✅ Total: 380 imágenes, 5 clases

📊 Precisión en prueba: 87.5%
💾 Modelo guardado en 'modelo_svm.pkl'
```

---

## PASO 4 — Iniciar el servidor Flask

```bash
python app.py
```

Verás:
```
✅ Modelo SVM cargado correctamente.
   Clases reconocidas: ['aloe_vera', 'bugambilia', 'hierbabuena', 'manzanilla', 'romero']
 * Running on http://0.0.0.0:5000
```

**Para probar que funciona**, abre en tu navegador:
```
http://localhost:5000/health
```
Debe responder: `{"status": "ok", "clases": [...]}`

---

## PASO 5 — Conocer la IP de tu PC

El celular y la PC deben estar en la **misma red WiFi**.

- **Windows:** Abre cmd → `ipconfig` → busca "Dirección IPv4"
- **Mac/Linux:** Abre terminal → `ifconfig` o `ip addr`

Ejemplo de IP: `192.168.1.105`

---

## PASO 6 — Actualizar el proyecto Android

### 6a. Reemplazar archivos Kotlin

Copia los archivos modificados a tu proyecto Android Studio:

| Archivo origen (este folder)  | Destino en Android Studio                                    |
|-------------------------------|--------------------------------------------------------------|
| `MainActivity.kt`             | `app/src/main/java/com/example/herbascan/MainActivity.kt`    |
| `PlantaResponse.kt`           | `app/src/main/java/com/example/herbascan/PlantaResponse.kt`  |

### 6b. Cambiar la IP en MainActivity.kt

Busca esta línea y pon la IP de tu PC:

```kotlin
private val BASE_URL = "http://192.168.1.XXX:5000/"
//                              ^^^^^^^^^^^^^^^^
//                              ← Cambia esto
```

### 6c. Verificar dependencias en build.gradle (app)

Asegúrate de tener estas dependencias en `app/build.gradle`:

```groovy
dependencies {
    // Retrofit para llamadas HTTP
    implementation 'com.squareup.retrofit2:retrofit:2.9.0'
    implementation 'com.squareup.retrofit2:converter-gson:2.9.0'
    implementation 'com.squareup.okhttp3:okhttp:4.12.0'
    implementation 'com.squareup.okhttp3:logging-interceptor:4.12.0'
}
```

### 6d. Permitir tráfico HTTP en AndroidManifest.xml

Dentro de `<application ...>` agrega:
```xml
android:usesCleartextTraffic="true"
```

### 6e. Agregar ProgressBar y txtConfianza al layout activity_main.xml

Dentro de tu layout agrega estos elementos:

```xml
<!-- Barra de carga (agregar cerca de los botones) -->
<ProgressBar
    android:id="@+id/progressBar"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:visibility="gone" />

<!-- Texto de confianza (agregar después de txtNombre) -->
<TextView
    android:id="@+id/txtConfianza"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:textSize="14sp"
    android:textColor="#4CAF50" />
```

---

## PASO 7 — Ejecutar y probar

1. ✅ `app.py` corriendo en tu PC
2. ✅ Celular y PC en la misma red WiFi
3. ✅ IP correcta en `MainActivity.kt`
4. ✅ Instala la app desde Android Studio en tu celular
5. ✅ Toma o selecciona una foto de planta → el SVM la clasifica

---

## Cómo funciona el SVM internamente

```
Imagen (JPG)
    │
    ▼
Redimensionar → 128×128 px
    │
    ├──► HOG (Histograma de Gradientes Orientados)
    │        Captura bordes y formas de hojas/flores
    │        → 1764 valores
    │
    └──► Histograma HSV
             Captura los colores de la planta
             → 96 valores (32 tono + 32 saturación + 32 brillo)
    │
    ▼
Vector de características (1860 valores)
    │
    ▼
StandardScaler → normalizar
    │
    ▼
SVM con kernel RBF → predice la clase
    │
    ▼
JSON: { nombre, propiedades, preparacion, confianza }
```

---

## Agregar nuevas plantas

1. Crea una carpeta `dataset/nombre_planta/` con sus imágenes
2. Agrega su información en el diccionario `INFO_PLANTAS` dentro de `train_model.py`
3. Vuelve a ejecutar `python train_model.py`
4. Reinicia `python app.py`

No necesitas cambiar nada en Android Studio.

---

## Solución de problemas

| Problema | Solución |
|----------|----------|
| "No se pudo conectar al servidor" | Verifica que app.py esté corriendo y la IP sea correcta |
| "Modelo no disponible" | Ejecuta `python train_model.py` primero |
| Baja precisión (<70%) | Agrega más imágenes al dataset (mín. 100 por clase) |
| Error de red en Android 9+ | Verifica `usesCleartextTraffic="true"` en Manifest |
