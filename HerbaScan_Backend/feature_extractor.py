"""
feature_extractor.py
Extrae características visuales de imágenes de plantas para el SVM.
Combina HOG (forma/textura) + Histograma de color (color de hojas/flores).
"""

import cv2
import numpy as np
from skimage.feature import hog


IMG_SIZE = (128, 128)  # Tamaño estándar al que se redimensionan todas las imágenes


def extraer_caracteristicas(imagen_bgr: np.ndarray) -> np.ndarray:
    """
    Recibe una imagen en formato BGR (como la lee OpenCV) y devuelve
    un vector 1-D de características listo para el SVM.

    Características extraídas:
      1. HOG  → captura bordes, formas y textura (1764 valores)
      2. Histograma HSV → captura el color de hojas y flores (96 valores)
    Total: 1860 valores por imagen.
    """

    # --- 1. Preprocesamiento ---
    img = cv2.resize(imagen_bgr, IMG_SIZE)

    # --- 2. HOG (Histogram of Oriented Gradients) ---
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hog_features = hog(
        gris,
        orientations=9,
        pixels_per_cell=(16, 16),
        cells_per_block=(2, 2),
        visualize=False,
        feature_vector=True,
    )

    # --- 3. Histograma de color en espacio HSV ---
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hist_h = cv2.calcHist([hsv], [0], None, [32], [0, 180]).flatten()  # Tono
    hist_s = cv2.calcHist([hsv], [1], None, [32], [0, 256]).flatten()  # Saturación
    hist_v = cv2.calcHist([hsv], [2], None, [32], [0, 256]).flatten()  # Brillo
    color_features = np.concatenate([hist_h, hist_s, hist_v])

    # Normalizar histograma para que no dependa del tamaño de imagen
    if color_features.sum() > 0:
        color_features = color_features / color_features.sum()

    # --- 4. Concatenar todo en un solo vector ---
    return np.concatenate([hog_features, color_features])


def cargar_imagen_desde_bytes(imagen_bytes: bytes) -> np.ndarray:
    """Convierte bytes recibidos por HTTP a un array numpy BGR."""
    arr = np.frombuffer(imagen_bytes, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("No se pudo decodificar la imagen recibida.")
    return img
