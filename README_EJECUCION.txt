HERBASCAN - INSTRUCCIONES

1. Abrir el proyecto en Android Studio.
2. Esperar sincronización de Gradle.
3. Conectar el celular con depuración USB activada.
4. Ejecutar la app con el botón Run.

IMPORTANTE:
El archivo modelo_herbascan.onnx NO viene incluido en el proyecto.
Debes copiar tu modelo ONNX dentro de:
app/src/main/assets/modelo_herbascan.onnx

Correcciones realizadas:
- Activado ViewBinding
- Actualizado compileSdk y targetSdk
- Agregadas dependencias Retrofit y OkHttp
- Mejorado manejo de errores del modelo ONNX
