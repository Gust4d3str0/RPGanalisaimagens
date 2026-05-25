from pathlib import Path
import shutil


BASE_DIR = Path(__file__).resolve().parent.parent
FEEDBACK_DIRS = [
    BASE_DIR / "feedback" / "acertos",
    BASE_DIR / "feedback" / "erros",
]
DATASET_TRAIN_DIR = BASE_DIR / "dataset" / "train"

EXTENSOES = {".jpg", ".jpeg", ".png", ".webp"}


def copiar_feedback():
    total = 0

    for feedback_dir in FEEDBACK_DIRS:
        if not feedback_dir.exists():
            continue

        for classe_dir in feedback_dir.iterdir():
            if not classe_dir.is_dir():
                continue

            destino_classe = DATASET_TRAIN_DIR / classe_dir.name
            destino_classe.mkdir(parents=True, exist_ok=True)

            for imagem in classe_dir.iterdir():
                if imagem.suffix.lower() not in EXTENSOES:
                    continue

                destino = destino_classe / f"feedback_{imagem.name}"

                if destino.exists():
                    continue

                shutil.copy2(imagem, destino)
                total += 1

    print(f"{total} imagem(ns) de feedback foram copiadas para dataset/train.")


if __name__ == "__main__":
    copiar_feedback()
