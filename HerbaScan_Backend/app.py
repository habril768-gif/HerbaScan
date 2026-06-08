"""
app.py
Servidor Flask que expone el endpoint /predict para la app HerbaScan.
Recibe una imagen vía POST multipart/form-data y devuelve la planta
identificada con su información medicinal en formato JSON.

REQUISITOS:
  pip install flask flask-cors scikit-learn scikit-image opencv-python-headless numpy

USO:
  python app.py
  El servidor escucha en http://0.0.0.0:5000
"""

import io
import pickle
import traceback

import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS

from feature_extractor import cargar_imagen_desde_bytes, extraer_caracteristicas

app = Flask(__name__)
CORS(app)  # Permite peticiones desde cualquier origen (necesario para Android)

# ─── Cargar modelo al iniciar el servidor ─────────────────────────────────────
try:
    with open("modelo_svm.pkl", "rb") as f:
        modelo_data = pickle.load(f)

    svm_model = modelo_data["svm"]
    scaler = modelo_data["scaler"]
    label_encoder = modelo_data["label_encoder"]
    info_plantas = modelo_data["info_plantas"]

    print("✅ Modelo SVM cargado correctamente.")
    print(f"   Clases reconocidas: {list(label_encoder.classes_)}")

except FileNotFoundError:
    print("⚠ ADVERTENCIA: No se encontró 'modelo_svm.pkl'.")
    print("  Ejecuta primero: python train_model.py")
    svm_model = None
    scaler = None
    label_encoder = None
    info_plantas = {}


# ─── Endpoint principal ────────────────────────────────────────────────────────
@app.route("/predict", methods=["POST"])
def predict():
    """
    Recibe una imagen de planta y devuelve la predicción.

    Request:  POST multipart/form-data con campo 'image'
    Response: JSON con campos: nombre, propiedades, preparacion, confianza
    """

    # Verificar que el modelo esté listo
    if svm_model is None:
        return jsonify({"error": "Modelo no disponible. Entrena el modelo primero."}), 503

    # Verificar que se envió una imagen
    if "image" not in request.files:
        return jsonify({"error": "No se recibió ninguna imagen. Campo esperado: 'image'"}), 400

    archivo = request.files["image"]

    if archivo.filename == "":
        return jsonify({"error": "El archivo recibido está vacío."}), 400

    try:
        # Leer y decodificar la imagen
        imagen_bytes = archivo.read()
        img = cargar_imagen_desde_bytes(imagen_bytes)

        # Extraer características
        features = extraer_caracteristicas(img).reshape(1, -1)

        # Escalar (igual que en el entrenamiento)
        features_sc = scaler.transform(features)

        # Predecir
        clase_idx = svm_model.predict(features_sc)[0]
        probas = svm_model.predict_proba(features_sc)[0]
        confianza = float(np.max(probas)) * 100

        clase_nombre = label_encoder.inverse_transform([clase_idx])[0]

        # Obtener información de la planta
        info = info_plantas.get(
            clase_nombre,
            {
                "nombre": f"🌿 {clase_nombre.replace('_', ' ').title()}",
                "propiedades": "Información no disponible para esta planta.",
                "preparacion": "Información no disponible para esta planta.",
            },
        )

        respuesta = {
            "nombre": info["nombre"],
            "propiedades": info["propiedades"],
            "preparacion": info["preparacion"],
            "confianza": round(confianza, 1),
            "clase_detectada": clase_nombre,
        }

        print(f"[PREDICCIÓN] {clase_nombre} — confianza: {confianza:.1f}%")
        return jsonify(respuesta), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Error al procesar la imagen: {str(e)}"}), 500


# ─── Endpoint de salud (para verificar que el servidor funciona) ───────────────
@app.route("/health", methods=["GET"])
def health():
    estado = "ok" if svm_model is not None else "modelo_no_cargado"
    clases = list(label_encoder.classes_) if (svm_model is not None and label_encoder is not None) else []
    return jsonify({"status": estado, "clases": clases}), 200


# ─── Iniciar servidor ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    # host='0.0.0.0' para que el celular pueda conectarse por la red local
    app.run(host="0.0.0.0", port=5000, debug=True)
