"""
convert_to_onnx.py
──────────────────
Convierte el modelo_svm.pkl al formato ONNX para usarlo
directamente en Android sin necesitar el servidor Python.

REQUISITOS:
  pip install skl2onnx onnx

USO:
  python convert_to_onnx.py

RESULTADO:
  Genera 'modelo_herbascan.onnx' en la misma carpeta.
  ► Copia ese archivo a:  ../app/src/main/assets/modelo_herbascan.onnx
"""

import pickle
import json
import numpy as np
from sklearn.pipeline import Pipeline
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

N_FEATURES = 1860   # HOG (1764) + HSV histograma (96)

print("📦 Cargando modelo_svm.pkl ...")
with open("modelo_svm.pkl", "rb") as f:
    data = pickle.load(f)

svm_model     = data["svm"]
scaler        = data["scaler"]
label_encoder = data["label_encoder"]

# ── 1. Construir pipeline sklearn (scaler + SVM) ──────────────────────────────
pipeline = Pipeline([
    ("scaler", scaler),
    ("svm",    svm_model),
])

# ── 2. Convertir a ONNX ───────────────────────────────────────────────────────
print("🔄 Convirtiendo a ONNX ...")
initial_type = [("float_input", FloatTensorType([None, N_FEATURES]))]
onx = convert_sklearn(
    pipeline,
    initial_types=initial_type,
    options={"zipmap": False},   # output: label (int64) + probabilities (float32[])
)

with open("modelo_herbascan.onnx", "wb") as f:
    f.write(onx.SerializeToString())

print("✅ modelo_herbascan.onnx generado correctamente.")

# ── 3. Guardar orden de clases para el app Android ────────────────────────────
classes = list(label_encoder.classes_)
with open("model_classes.json", "w", encoding="utf-8") as f:
    json.dump({"classes": classes}, f, ensure_ascii=False, indent=2)

print(f"✅ model_classes.json generado con {len(classes)} clases:")
for i, c in enumerate(classes):
    print(f"   [{i}] {c}")

print()
print("📋 PASOS SIGUIENTES:")
print("   1. Copia 'modelo_herbascan.onnx' → app/src/main/assets/")
print("   2. El archivo 'plantas_info.json' ya está en assets/")
print("   3. Compila y exporta el APK desde Android Studio")
print("   4. El servidor app.py ya NO es necesario para la app.")
