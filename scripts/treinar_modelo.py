from pathlib import Path
import json

import tensorflow as tf
from tensorflow.keras import layers, models


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
TRAIN_DIR = DATASET_DIR / "train"
VALIDATION_DIR = DATASET_DIR / "validation"
MODELOS_DIR = BASE_DIR / "modelos"

IMAGE_SIZE = (64, 64)
BATCH_SIZE = 32
EPOCHS = 15


def verificar_dataset():
    if not TRAIN_DIR.exists() or not VALIDATION_DIR.exists():
        raise FileNotFoundError(
            "As pastas dataset/train e dataset/validation precisam existir."
        )

    classes = sorted([p.name for p in TRAIN_DIR.iterdir() if p.is_dir()])

    if len(classes) != 10:
        raise ValueError(
            f"Foram encontradas {len(classes)} classes em dataset/train. "
            "O trabalho pede 10 classes."
        )

    for classe in classes:
        qtd_treino = len([p for p in (TRAIN_DIR / classe).glob("*") if p.is_file()])
        qtd_validacao = len([p for p in (VALIDATION_DIR / classe).glob("*") if p.is_file()])

        if qtd_treino == 0:
            raise ValueError(f"A classe '{classe}' não possui imagens de treino.")

        if qtd_validacao == 0:
            raise ValueError(f"A classe '{classe}' não possui imagens de validação.")

    return classes


def criar_datasets():
    train_ds = tf.keras.utils.image_dataset_from_directory(
        TRAIN_DIR,
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="categorical",
        shuffle=True,
    )

    validation_ds = tf.keras.utils.image_dataset_from_directory(
        VALIDATION_DIR,
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode="categorical",
        shuffle=False,
    )

    class_names = train_ds.class_names

    normalization = layers.Rescaling(1.0 / 255)

    train_ds = train_ds.map(lambda x, y: (normalization(x), y))
    validation_ds = validation_ds.map(lambda x, y: (normalization(x), y))

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().shuffle(1000).prefetch(buffer_size=AUTOTUNE)
    validation_ds = validation_ds.cache().prefetch(buffer_size=AUTOTUNE)

    return train_ds, validation_ds, class_names


def criar_modelo(num_classes):
    model = models.Sequential([
        layers.Input(shape=(64, 64, 3)),

        layers.Conv2D(32, (3, 3), activation="relu"),
        layers.MaxPooling2D((2, 2)),

        layers.Conv2D(64, (3, 3), activation="relu"),
        layers.MaxPooling2D((2, 2)),

        layers.Conv2D(128, (3, 3), activation="relu"),
        layers.MaxPooling2D((2, 2)),

        layers.Flatten(),

        layers.Dense(128, activation="relu"),
        layers.Dropout(0.3),

        layers.Dense(num_classes, activation="softmax"),
    ])

    model.compile(
        optimizer="adam",
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    return model


def salvar_labels(class_names):
    labels = {str(i): nome for i, nome in enumerate(class_names)}
    MODELOS_DIR.mkdir(exist_ok=True)

    with open(MODELOS_DIR / "labels.json", "w", encoding="utf-8") as f:
        json.dump(labels, f, ensure_ascii=False, indent=2)

    print("Labels salvos em modelos/labels.json")
    print(labels)


def main():
    print("Verificando dataset...")
    verificar_dataset()

    print("Carregando imagens...")
    train_ds, validation_ds, class_names = criar_datasets()

    print("Classes encontradas:")
    for i, nome in enumerate(class_names):
        print(f"{i}: {nome}")

    print("Criando modelo CNN...")
    model = criar_modelo(num_classes=len(class_names))
    model.summary()

    print("Treinando modelo...")
    model.fit(
        train_ds,
        validation_data=validation_ds,
        epochs=EPOCHS,
    )

    MODELOS_DIR.mkdir(exist_ok=True)

    caminho_modelo = MODELOS_DIR / "modelo_fantasia.h5"
    model.save(caminho_modelo)

    salvar_labels(class_names)

    print(f"Modelo salvo em: {caminho_modelo}")


if __name__ == "__main__":
    main()
