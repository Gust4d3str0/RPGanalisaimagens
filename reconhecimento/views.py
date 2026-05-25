from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from django.views.generic import TemplateView

from .model_loader import prever_classe
from .feedback_service import salvar_feedback


EMOJIS_CLASSES = {
    "espada": "⚔️",
    "escudo": "🛡️",
    "arco": "🏹",
    "pocao": "🧪",
    "poção": "🧪",
    "grimorio": "📖",
    "grimório": "📖",
    "cajado": "🪄",
    "elmo": "🪖",
    "bau": "🧰",
    "baú": "🧰",
    "castelo": "🏰",
    "dragao": "🐉",
    "dragão": "🐉",
}

LIMIAR_CONFIANCA = 50.0


class HomePageView(TemplateView):
    template_name = "index.html"


class HealthView(APIView):
    def get(self, request):
        return Response({
            "status": "ok",
            "mensagem": "API de reconhecimento de imagens funcionando."
        })


class ReconhecerImagemView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        if "imagem" not in request.FILES:
            return Response(
                {
                    "erro": "Envie uma imagem no campo 'imagem'.",
                    "exemplo": "form-data -> imagem -> File"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        imagem = request.FILES["imagem"]

        try:
            resultado = prever_classe(imagem)
            classe = resultado.get("classe", "")
            confianca = resultado.get("confianca", 0)

            identificado = confianca >= LIMIAR_CONFIANCA
            emoji = EMOJIS_CLASSES.get(classe, "✨")

            resultado["emoji"] = emoji if identificado else "❌"
            resultado["identificado"] = identificado
            resultado["mensagem"] = (
                f"Imagem reconhecida como {classe}."
                if identificado
                else "Não consegui identificar a imagem com segurança."
            )

            return Response(resultado, status=status.HTTP_200_OK)

        except FileNotFoundError as erro:
            return Response(
                {
                    "erro": str(erro),
                    "dica": "Treine o modelo primeiro ou coloque o .h5 na pasta modelos."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        except Exception as erro:
            return Response(
                {
                    "erro": "Não foi possível processar a imagem.",
                    "detalhes": str(erro)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class FeedbackImagemView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        if "imagem" not in request.FILES:
            return Response(
                {"erro": "Envie a imagem no campo 'imagem'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        acertou_texto = str(request.data.get("acertou", "")).lower().strip()

        if acertou_texto not in ["true", "false", "1", "0", "sim", "nao", "não"]:
            return Response(
                {"erro": "Envie o campo 'acertou' como true ou false."},
                status=status.HTTP_400_BAD_REQUEST
            )

        acertou = acertou_texto in ["true", "1", "sim"]

        try:
            registro = salvar_feedback(
                imagem=request.FILES["imagem"],
                classe_prevista=request.data.get("classe_prevista", ""),
                confianca=request.data.get("confianca", ""),
                acertou=acertou,
                classe_correta=request.data.get("classe_correta", ""),
            )

            return Response(
                {
                    "status": "ok",
                    "mensagem": "Feedback salvo com sucesso.",
                    "registro": registro,
                    "dica": "Depois você pode usar as imagens da pasta feedback para melhorar o treinamento."
                },
                status=status.HTTP_201_CREATED
            )

        except ValueError as erro:
            return Response(
                {"erro": str(erro)},
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as erro:
            return Response(
                {
                    "erro": "Não foi possível salvar o feedback.",
                    "detalhes": str(erro)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
