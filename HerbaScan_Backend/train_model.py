"""
train_model.py
Entrena el modelo SVM con las imágenes de plantas medicinales
y guarda el modelo entrenado en 'modelo_svm.pkl'.

ESTRUCTURA DE CARPETAS ESPERADA:
  dataset/
    Balletilla/
    Berenjena silvestre/
    Bugambilia/
    Estafiate/
    Guanabo/
    Guayabo/
    Pata de vaca/
    Ruda/
    Sangredado/
    Suelda con suelda/

USO:
  python train_model.py
"""

import os
import pickle
import numpy as np
import cv2
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import classification_report, accuracy_score
from feature_extractor import extraer_caracteristicas

# ─────────────────────────────────────────────────────────────────────────────
# INFORMACIÓN DE CADA PLANTA
# ⚠️ El nombre de cada clave debe coincidir EXACTAMENTE con el nombre
#    de la carpeta dentro de dataset/
# ─────────────────────────────────────────────────────────────────────────────
INFO_PLANTAS = {

    "Balletilla": {
        "nombre": "🌿 Balletilla (Alpinia zerumbet)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Reduce la presión arterial alta\n"
            "• Efecto diurético\n"
            "• Alivia dolores de cabeza\n"
            "• Propiedades antiinflamatorias\n"
            "• Ayuda con problemas renales"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Hervir 5 hojas de balletilla en 1 litro de agua durante 10 minutos. "
            "Colar y tomar 2-3 tazas al día. También se puede usar la raíz."
        ),
    },

    "Berenjena silvestre": {
        "nombre": "🍆 Berenjena silvestre (Solanum torvum)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Controla el colesterol\n"
            "• Regula el azúcar en sangre (antidiabética)\n"
            "• Propiedades antioxidantes\n"
            "• Antiinflamatoria\n"
            "• Ayuda con problemas hepáticos"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Cortar el fruto en rodajas y hervir en agua durante 15 minutos. "
            "Tomar el líquido resultante en ayunas, una taza al día."
        ),
    },

    "Bugambilia": {
        "nombre": "🌸 Bugambilia (Bougainvillea glabra)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Alivia la tos y gripe\n"
            "• Reduce problemas respiratorios\n"
            "• Efecto antiinflamatorio\n"
            "• Propiedades antioxidantes\n"
            "• Ayuda con el asma"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Hervir 5-6 flores de bugambilia en 1 litro de agua durante 10 minutos. "
            "Colar y tomar como té 2-3 veces al día con miel de abeja."
        ),
    },

    "Estafiate": {
        "nombre": "🌿 Estafiate (Artemisia ludoviciana)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Alivia dolores estomacales\n"
            "• Elimina parásitos intestinales\n"
            "• Reduce la fiebre\n"
            "• Propiedades antiespasmódicas\n"
            "• Regula la menstruación"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Hervir un manojo pequeño de estafiate en 1 litro de agua por 10 minutos. "
            "Colar y tomar una taza antes de cada comida. No usar en embarazo."
        ),
    },

    "Guanabo": {
        "nombre": "🌳 Guanábana (Annona muricata)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Propiedades anticancerígenas (en estudio)\n"
            "• Antiparasitario natural\n"
            "• Regula la presión arterial\n"
            "• Efecto sedante y relajante\n"
            "• Antiinflamatorio"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Hervir 10 hojas de guanábana en 1 litro de agua por 15 minutos. "
            "Tomar una taza en ayunas y otra antes de dormir. "
            "No exceder 3 tazas al día."
        ),
    },

    "Guayabo": {
        "nombre": "🍃 Guayabo (Psidium guajava)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Detiene la diarrea y disentería\n"
            "• Rico en vitamina C, fortalece el sistema inmune\n"
            "• Controla la glucosa en sangre\n"
            "• Cicatrizante bucal\n"
            "• Antiinflamatorio"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Hervir 8-10 hojas de guayabo en 1 litro de agua por 10 minutos. "
            "Colar y tomar 2 tazas al día. Para diarrea, tomar en ayunas."
        ),
    },

    "Pata de vaca": {
        "nombre": "🌿 Pata de Vaca (Bauhinia forficata)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Controla el azúcar en sangre (hipoglucemiante)\n"
            "• Diurética, ayuda a los riñones\n"
            "• Reduce el colesterol\n"
            "• Propiedades antioxidantes\n"
            "• Antiinflamatoria"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Hervir 4-5 hojas de pata de vaca en 1 litro de agua por 10 minutos. "
            "Colar y tomar una taza antes de cada comida principal. "
            "Ideal para diabéticos tipo 2."
        ),
    },

    "Ruda": {
        "nombre": "🌿 Ruda (Ruta graveolens)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Alivia dolores menstruales\n"
            "• Propiedades antiespasmódicas\n"
            "• Reduce la ansiedad y nerviosismo\n"
            "• Repelente natural de insectos\n"
            "• Antiinflamatoria"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Agregar 3-4 ramas pequeñas de ruda en agua caliente y reposar 5 minutos tapado. "
            "Tomar máximo 1 taza al día. ⚠️ No usar durante el embarazo. "
            "En dosis altas puede ser tóxica."
        ),
    },

    "Sangredado": {
        "nombre": "🌳 Sangre de Drago (Croton lechleri)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Cicatrizante poderoso (interno y externo)\n"
            "• Alivia úlceras estomacales\n"
            "• Antidiarreico\n"
            "• Propiedades antimicrobianas\n"
            "• Antiinflamatorio"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Para uso interno: diluir 10 gotas de la resina en un vaso de agua tibia "
            "y tomar en ayunas. Para heridas externas: aplicar la resina directamente "
            "sobre la zona afectada."
        ),
    },

    "Suelda con suelda": {
        "nombre": "🌿 Suelda con Suelda (Commelina diffusa)",
        "propiedades": (
            "💚 Propiedades medicinales:\n\n"
            "• Acelera la soldadura de huesos fracturados\n"
            "• Antiinflamatoria\n"
            "• Cicatrizante de heridas\n"
            "• Alivia dolores articulares\n"
            "• Uso en contusiones y golpes"
        ),
        "preparacion": (
            "☕ Preparación:\n\n"
            "Hervir un manojo de hojas y tallos en 1 litro de agua por 15 minutos. "
            "Tomar 2 tazas al día. También se puede aplicar la planta machacada "
            "directamente sobre la zona afectada como cataplasma."
        ),
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# FUNCIONES DE ENTRENAMIENTO (no modificar)
# ─────────────────────────────────────────────────────────────────────────────

def cargar_dataset(ruta_dataset: str):
    X, y = [], []
    clases = sorted(os.listdir(ruta_dataset))

    for clase in clases:
        carpeta = os.path.join(ruta_dataset, clase)
        if not os.path.isdir(carpeta):
            continue

        archivos = [
            f for f in os.listdir(carpeta)
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        ]

        print(f"  [{clase}] → {len(archivos)} imágenes")

        for archivo in archivos:
            ruta_img = os.path.join(carpeta, archivo)
            img = cv2.imread(ruta_img)
            if img is None:
                continue
            try:
                features = extraer_caracteristicas(img)
                X.append(features)
                y.append(clase)
            except Exception as e:
                print(f"    ⚠ Error en {archivo}: {e}")

    return np.array(X), np.array(y)


def entrenar():
    ruta_dataset = "dataset"

    if not os.path.exists(ruta_dataset):
        print("❌ No se encontró la carpeta 'dataset/'.")
        return

    print("📂 Cargando dataset...")
    X, y = cargar_dataset(ruta_dataset)
    print(f"\n✅ Total: {len(X)} imágenes, {len(set(y))} clases\n")

    if len(X) == 0:
        print("❌ No se encontraron imágenes.")
        return

    le = LabelEncoder()
    y_enc = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
    )

    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc  = scaler.transform(X_test)

    print("🔧 Buscando mejores hiperparámetros...")
    param_grid = {
        "C":      [0.1, 1, 10, 100],
        "gamma":  ["scale", "auto", 0.001, 0.01],
        "kernel": ["rbf", "poly"],
    }

    svm = GridSearchCV(
        SVC(probability=True), param_grid,
        cv=5, scoring="accuracy", n_jobs=-1, verbose=1,
    )
    svm.fit(X_train_sc, y_train)

    print(f"\n✅ Mejores parámetros: {svm.best_params_}")

    y_pred = svm.predict(X_test_sc)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n📊 Precisión en prueba: {acc * 100:.1f}%\n")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    modelo = {
        "svm":           svm.best_estimator_,
        "scaler":        scaler,
        "label_encoder": le,
        "info_plantas":  INFO_PLANTAS,
    }

    with open("modelo_svm.pkl", "wb") as f:
        pickle.dump(modelo, f)

    print("💾 Modelo guardado en 'modelo_svm.pkl'")


if __name__ == "__main__":
    entrenar()