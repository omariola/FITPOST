"""
Módulo responsável por analisar a foto do aluno e gerar
uma legenda criativa e coerente com a atividade praticada.

Usa a API da Anthropic (Claude) com suporte a imagem (visão),
pedindo uma resposta estruturada em JSON.
"""

import os
import base64
import json
import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

MODEL = "claude-sonnet-4-6"  # ajuste conforme o modelo disponível na sua conta

PROMPT_SISTEMA = """
Você é um assistente de marketing digital especializado em academias de
ginástica e personal trainers. Sua tarefa é observar a foto de um aluno
treinando e gerar uma publicação para redes sociais (Instagram) que seja:

- Motivacional e criativa
- Coerente com a atividade física identificada na imagem
- Escrita em português do Brasil
- Curta (até 3-4 frases na legenda)

Responda APENAS em JSON válido, sem markdown, sem texto antes ou depois,
seguindo exatamente este formato:

{
  "atividade_detectada": "nome curto da atividade, ex: musculação - agachamento",
  "legenda": "texto da legenda pronta para postar, com emojis quando fizer sentido",
  "hashtags": "lista de 6 a 10 hashtags relevantes separadas por espaço, ex: #treino #academia"
}
"""


def _codificar_imagem_base64(caminho_arquivo):
    with open(caminho_arquivo, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _media_type(caminho_arquivo):
    ext = caminho_arquivo.lower().rsplit(".", 1)[-1]
    tipos = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp",
        "gif": "image/gif",
    }
    return tipos.get(ext, "image/jpeg")


def gerar_post_a_partir_da_foto(caminho_imagem, nome_academia=None):
    """
    Recebe o caminho de uma imagem local, envia para a API da Anthropic
    e retorna um dicionário com atividade_detectada, legenda e hashtags.
    """
    imagem_b64 = _codificar_imagem_base64(caminho_imagem)
    media_type = _media_type(caminho_imagem)

    contexto_extra = ""
    if nome_academia:
        contexto_extra = f"\nA academia se chama '{nome_academia}', você pode citá-la na legenda se fizer sentido."

    mensagem = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=PROMPT_SISTEMA + contexto_extra,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": imagem_b64,
                        },
                    },
                    {
                        "type": "text",
                        "text": "Aqui está a foto do aluno treinando. Gere o post seguindo as instruções.",
                    },
                ],
            }
        ],
    )

    texto_resposta = "".join(
        bloco.text for bloco in mensagem.content if bloco.type == "text"
    ).strip()

    # Remove possíveis blocos de markdown, por segurança
    texto_resposta = texto_resposta.replace("```json", "").replace("```", "").strip()

    try:
        dados = json.loads(texto_resposta)
    except json.JSONDecodeError:
        # fallback caso o modelo não retorne um JSON perfeito
        dados = {
            "atividade_detectada": "atividade física",
            "legenda": texto_resposta[:280],
            "hashtags": "#treino #academia #foco #evolucao #saude #motivacao",
        }

    return dados
