# API de Reconhecimento de Imagens - Tema Fantasia/RPG

Projeto em **Django REST Framework** para carregar um modelo `.h5` treinado com TensorFlow/Keras e reconhecer imagens enviadas pela API.

## Tema escolhido

A ideia é trocar o CIFAR-10 padrão por um tema mais legal:

1. espada
2. escudo
3. arco
4. pocao
5. grimorio
6. cajado
7. elmo
8. bau
9. castelo
10. dragao

> Importante: se você trocar as classes do CIFAR-10, não basta renomear as classes. Você precisa treinar um novo modelo com imagens dessas novas categorias.

---

## Estrutura do projeto

```text
api_reconhecimento_fantasia/
├── api_fantasia/
├── reconhecimento/
├── modelos/
│   ├── coloque_o_modelo_aqui.txt
│   └── labels.json
├── scripts/
│   └── treinar_modelo.py
├── dataset/
│   ├── train/
│   └── validation/
├── manage.py
└── requirements.txt
```

---

## 1. Instalar dependências

```bash
pip install -r requirements.txt
```

---

## 2. Colocar imagens no dataset

Coloque imagens nas pastas:

```text
dataset/train/espada/
dataset/train/escudo/
dataset/train/arco/
...
dataset/validation/dragao/
```

Recomendação para trabalho escolar:

- Mínimo: 50 imagens por classe.
- Melhor: 100 a 200 imagens por classe.
- Separe mais ou menos 80% para treino e 20% para validação.
- Use imagens `.jpg`, `.jpeg` ou `.png`.

Exemplo:

```text
dataset/train/espada/espada_001.jpg
dataset/train/espada/espada_002.jpg

dataset/validation/espada/espada_101.jpg
dataset/validation/espada/espada_102.jpg
```

---

## 3. Treinar o modelo

Depois de colocar as imagens, rode:

```bash
python scripts/treinar_modelo.py
```

Isso vai gerar:

```text
modelos/modelo_fantasia.h5
modelos/labels.json
```

---

## 4. Rodar a API

```bash
python manage.py runserver
```

---

## 5. Testar no navegador

```text
http://127.0.0.1:8000/api/health/
```

---

## 6. Testar reconhecimento de imagem

Use Postman, Insomnia ou Thunder Client.

Método:

```text
POST
```

URL:

```text
http://127.0.0.1:8000/api/reconhecer/
```

Body:

```text
form-data
campo: imagem
tipo: File
```

Resposta esperada:

```json
{
  "classe": "espada",
  "indice": 0,
  "confianca": 92.45,
  "top3": [
    {"classe": "espada", "indice": 0, "confianca": 92.45},
    {"classe": "cajado", "indice": 5, "confianca": 4.12},
    {"classe": "arco", "indice": 2, "confianca": 1.80}
  ]
}
```

---

## Observação importante

Esse projeto já está pronto para receber o modelo `.h5`, mas o arquivo `.h5` real precisa ser gerado depois de treinar com as imagens.

Se você já tiver um modelo treinado no Colab, coloque ele na pasta:

```text
modelos/modelo_fantasia.h5
```

E garanta que o arquivo `labels.json` tenha as classes na mesma ordem do treinamento.

---

## Interface web bonitinha

Além da API, o projeto tem uma Home Page para enviar imagem arrastando ou escolhendo arquivo.

Depois de rodar:

```bash
python manage.py runserver
```

Acesse:

```text
http://127.0.0.1:8000/
```

A tela mostra:

- prévia da imagem enviada;
- botão para reconhecer;
- classe reconhecida;
- emoji da classe;
- porcentagem de confiança;
- top 3 previsões;
- ❌ quando a confiança for baixa.

O limite usado para considerar uma imagem como identificada está em:

```python
LIMIAR_CONFIANCA = 50.0
```

no arquivo:

```text
reconhecimento/views.py
```


---

## Sistema de feedback para melhorar o treinamento

A interface agora pergunta:

```text
O modelo acertou a imagem?
```

Você pode marcar:

```text
✅ Acertou
```

ou

```text
❌ Errou
```

Se errar, a tela pede a classe correta.

O feedback é salvo em:

```text
feedback/acertos/<classe>/
feedback/erros/<classe_correta>/
feedback/feedback_log.jsonl
```

Isso serve para juntar novas imagens e melhorar o próximo treinamento.

Para jogar essas imagens para o dataset de treino, rode:

```bash
python scripts/adicionar_feedback_ao_dataset.py
```

Depois treine novamente:

```bash
python scripts/treinar_modelo.py
```

Atenção: o feedback não melhora o modelo sozinho na hora. Ele salva exemplos novos para você retreinar o modelo depois.
