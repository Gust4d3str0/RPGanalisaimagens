import json
from pathlib import Path

import numpy as np
from PIL import Image
from django.conf import settings
from tensorflow.keras.models import load_model


MODEL_PATH = Path(settings.BASE_DIR) / "modelos" / "modelo_fantasia.h5"
LABELS_PATH = Path(settings.BASE_DIR) / "modelos" / "labels.json"

# O tamanho precisa ser igual ao usado no treinamento.
IMAGE_SIZE = (64, 64)

_model = None
_labels = None


def carregar_labels():
    global _labels

    if _labels is not None:
        return _labels

    if not LABELS_PATH.exists():
        raise FileNotFoundError(
            "Arquivo modelos/labels.json não encontrado. "
            "Treine o modelo ou crie o labels.json com as classes."
        )

    with open(LABELS_PATH, "r", encoding="utf-8") as f:
        _labels = json.load(f)

    return _labels


def carregar_modelo():
    global _model

    if _model is not None:
        return _model

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Modelo não encontrado. Coloque o arquivo em modelos/modelo_fantasia.h5 "
            "ou rode python scripts/treinar_modelo.py."
        )

    _model = load_model(MODEL_PATH)
    return _model


def preparar_imagem(arquivo_imagem):
    """
    Recebe um arquivo enviado pela API, converte para RGB,
    redimensiona para 64x64 e normaliza os pixels entre 0 e 1.
    """
    img = Image.open(arquivo_imagem).convert("RGB")
    img = img.resize(IMAGE_SIZE)

    array = np.array(img).astype("float32") / 255.0
    array = np.expand_dims(array, axis=0)

    return array


def prever_classe(arquivo_imagem):
    model = carregar_modelo()
    labels = carregar_labels()

    imagem_preparada = preparar_imagem(arquivo_imagem)

    predicao = model.predict(imagem_preparada, verbose=0)[0]

    indice = int(np.argmax(predicao))
    confianca = float(predicao[indice])

    top_indices = np.argsort(predicao)[::-1][:3]

    top3 = [
        {
            "classe": labels[str(int(i))] if isinstance(labels, dict) else labels[int(i)],
            "indice": int(i),
            "confianca": round(float(predicao[i]) * 100, 2),
        }
        for i in top_indices
    ]

    classe = labels[str(indice)] if isinstance(labels, dict) else labels[indice]

    return {
        "classe": classe,
        "indice": indice,
        "confianca": round(confianca * 100, 2),
        "top3": top3,
    }
