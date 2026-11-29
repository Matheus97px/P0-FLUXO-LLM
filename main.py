import logging
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("organizador_tarefas")


def carregar_configuracao() -> dict:
    """Carrega e valida credenciais e parâmetros do modelo a partir das variáveis de ambiente."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "sua_chave_de_api_aqui":
        logger.error("Falha na configuração: GEMINI_API_KEY ausente ou não configurada.")
        raise ValueError(
            "Chave de API não encontrada. Configure GEMINI_API_KEY no arquivo .env "
            "(use o .env.example como modelo)."
        )

    modelo = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen").strip()

    try:
        temperatura = float(os.getenv("GEMINI_TEMPERATURE", "0.2"))
        max_tokens = int(os.getenv("GEMINI_MAX_TOKENS", "1024"))
    except ValueError as exc:
        logger.error("Parâmetros numéricos inválidos nas variáveis de ambiente.")
        raise ValueError(
            "Configuração inválida: GEMINI_TEMPERATURE deve ser decimal e GEMINI_MAX_TOKENS inteiro."
        ) from exc

    logger.info("Configuração carregada com sucesso (modelo=%s, temp=%.2f).", modelo, temperatura)
    return {
        "api_key": api_key,
        "modelo": modelo,
        "temperatura": temperatura,
        "max_tokens": max_tokens,
    }


def capturar_entrada() -> str:
    """Captura a entrada textual pelo terminal e impede o envio de textos vazios."""
    print("=== Organizador de Tarefas e Prazos ===")
    texto = input("Cole a mensagem ou aviso desorganizado:\n> ").strip()

    if not texto:
        logger.warning("Execução interrompida: usuário informou entrada vazia.")
        raise ValueError(
            "Entrada vazia não permitida. Informe um texto ou mensagem para organizar."
        )

    logger.info("Entrada textual capturada (%d caracteres).", len(texto))
    return texto


def preparar_solicitacao(texto_usuario: str) -> str:
    """Monta o prompt estruturado para envio ao modelo."""
    return (
        "Extraia as tarefas, prazos e informações importantes do texto abaixo. "
        "Organize a saída em tópicos claros (Tarefas, Prazos/Data e Prioridade). "
        "Se alguma data não estiver explícita, indique 'Não informado'.\n\n"
        f"Texto:\n{texto_usuario}"
    )


def chamar_modelo(config: dict, prompt: str) -> str:
    """Realiza a chamada à API do Gemini e trata falhas de rede, autenticação e serviço."""
    logger.info("Enviando solicitação ao modelo %s...", config["modelo"])
    try:
        client = genai.Client(api_key=config["api_key"])
        response = client.models.generate_content(
            model=config["modelo"],
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=config["temperatura"],
                max_output_tokens=config["max_tokens"],
            ),
        )
        logger.info("Resposta recebida com sucesso do servidor.")
        return response.text or ""
    except errors.ClientError as exc:
        logger.error("Erro de cliente na API (status=%s).", exc.code)
        if exc.code in (400, 401, 403):
            raise PermissionError(
                "Credencial inválida ou sem permissão de acesso. Verifique sua GEMINI_API_KEY."
            ) from exc
        raise RuntimeError(
            f"Erro na requisição ao modelo (código {exc.code}). Verifique os parâmetros enviados."
        ) from exc
    except errors.ServerError as exc:
        logger.error("Indisponibilidade temporária no servidor do modelo.")
        raise ConnectionError(
            "O serviço do LLM está temporariamente indisponível ou sobrecarregado. Tente novamente em instantes."
        ) from exc
    except TimeoutError as exc:
        logger.error("Timeout na chamada ao modelo.")
        raise TimeoutError(
            "Tempo limite excedido ao aguardar resposta do servidor do LLM."
        ) from exc
    except Exception as exc:
        logger.error("Falha inesperada de comunicação com a API.")
        raise ConnectionError(
            "Falha de comunicação ao conectar com o serviço do LLM. Verifique sua conexão com a internet."
        ) from exc


def tratar_resposta(resposta_bruta: str) -> str:
    """Valida e limpa a resposta retornada pelo modelo."""
    resposta_limpa = resposta_bruta.strip()
    if not resposta_limpa:
        logger.warning("Modelo retornou conteúdo vazio.")
        raise RuntimeError(
            "O modelo retornou uma resposta vazia ou em formato inesperado."
        )
    return resposta_limpa


def apresentar_resultado(resultado: str) -> None:
    """Exibe o resultado final formatado para o usuário."""
    print("\n=== Resultado Organizado ===")
    print(resultado)


def main() -> None:
    try:
        config = carregar_configuracao()
        texto_usuario = capturar_entrada()
        prompt = preparar_solicitacao(texto_usuario)
        resposta_bruta = chamar_modelo(config, prompt)
        resultado = tratar_resposta(resposta_bruta)
        apresentar_resultado(resultado)
    except (ValueError, PermissionError, ConnectionError, TimeoutError, RuntimeError) as erro:
        print(f"\n[Erro] {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()