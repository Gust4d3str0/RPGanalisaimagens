from pathlib import Path
import random
import shutil


BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "dataset" / "raw"
TRAIN_DIR = BASE_DIR / "dataset" / "train"
VALIDATION_DIR = BASE_DIR / "dataset" / "validation"

EXTENSOES_VALIDAS = [".jpg", ".jpeg", ".png", ".webp"]

PORCENTAGEM_TREINO = 0.8


def limpar_pasta(pasta):
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.mkdir(parents=True, exist_ok=True)


def dividir_dataset():
    if not RAW_DIR.exists():
        print("A pasta dataset/raw não existe. Rode primeiro o baixar_imagens.py")
        return

    limpar_pasta(TRAIN_DIR)
    limpar_pasta(VALIDATION_DIR)

    for pasta_classe in RAW_DIR.iterdir():
        if not pasta_classe.is_dir():
            continue

        classe = pasta_classe.name

        imagens = [
            img for img in pasta_classe.iterdir()
            if img.suffix.lower() in EXTENSOES_VALIDAS
        ]

        random.shuffle(imagens)

        quantidade_treino = int(len(imagens) * PORCENTAGEM_TREINO)

        imagens_treino = imagens[:quantidade_treino]
        imagens_validacao = imagens[quantidade_treino:]

        pasta_train = TRAIN_DIR / classe
        pasta_validation = VALIDATION_DIR / classe

        pasta_train.mkdir(parents=True, exist_ok=True)
        pasta_validation.mkdir(parents=True, exist_ok=True)

        for img in imagens_treino:
            shutil.copy2(img, pasta_train / img.name)

        for img in imagens_validacao:
            shutil.copy2(img, pasta_validation / img.name)

        print(f"{classe}: {len(imagens_treino)} treino | {len(imagens_validacao)} validação")


if __name__ == "__main__":
    dividir_dataset()