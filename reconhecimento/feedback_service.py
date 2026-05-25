import json
import re
import uuid
from datetime import datetime
from pathlib import Path

from django.conf import settings


CLASSES_VALIDAS = {
    "espada",
    "escudo",
    "arco",
    "pocao",
    "grimorio",
    "cajado",
    "elmo",
    "bau",
    "castelo",
    "dragao",
}


def limpar_nome_classe(nome):
    nome = (nome or "").strip().lower()
    substituicoes = {
        "poção": "pocao",
        "grimório": "grimorio",
        "baú": "bau",
        "dragão": "dragao",
    }
    nome = substituicoes.get(nome, nome)
    nome = re.sub(r"[^a-z0-9_-]", "", nome)
    return nome


def salvar_feedback(imagem, classe_prevista, confianca, acertou, classe_correta=None):
    """
    Salva a imagem enviada pelo usuário em uma pasta organizada para melhorar o dataset depois.

    Se acertou:
        feedback/acertos/<classe_prevista>/

    Se errou:
        feedback/erros/<classe_correta>/

    Também salva um log JSONL com os metadados da previsão.
    """
    classe_prevista = limpar_nome_classe(classe_prevista)
    classe_correta = limpar_nome_classe(classe_correta)

    if classe_prevista not in CLASSES_VALIDAS:
        classe_prevista = "desconhecido"

    if acertou:
        classe_final = classe_prevista
        pasta_destino = Path(settings.BASE_DIR) / "feedback" / "acertos" / classe_final
    else:
        if classe_correta not in CLASSES_VALIDAS:
            raise ValueError("Quando o modelo erra, informe uma classe_correta válida.")
        classe_final = classe_correta
        pasta_destino = Path(settings.BASE_DIR) / "feedback" / "erros" / classe_final

    pasta_destino.mkdir(parents=True, exist_ok=True)

    extensao = Path(imagem.name).suffix.lower()
    if extensao not in [".jpg", ".jpeg", ".png", ".webp"]:
        extensao = ".jpg"

    nome_arquivo = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}{extensao}"
    caminho_arquivo = pasta_destino / nome_arquivo

    with open(caminho_arquivo, "wb") as destino:
        for chunk in imagem.chunks():
            destino.write(chunk)

    registro = {
        "data_hora": datetime.now().isoformat(timespec="seconds"),
        "arquivo": str(caminho_arquivo.relative_to(Path(settings.BASE_DIR))),
        "acertou": bool(acertou),
        "classe_prevista": classe_prevista,
        "classe_correta": classe_final,
        "confianca": confianca,
    }

    log_path = Path(settings.BASE_DIR) / "feedback" / "feedback_log.jsonl"
    with open(log_path, "a", encoding="utf-8") as log:
        log.write(json.dumps(registro, ensure_ascii=False) + "\n")

    return registro
