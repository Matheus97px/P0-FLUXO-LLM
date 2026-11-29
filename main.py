import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import errors


def carregar_configuracao() -> str:
    """Carrega e valida a chave de API a partir das variáveis de ambiente."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "sua_chave_de_api_aqui":
        raise ValueError(
            "Chave de API não encontrada. Configure GEMINI_API_KEY no arquivo .env "
            "(use o .env.example como modelo)."
        )
    return api_key


def capturar_entrada() -> str:
    """Captura a entrada textual pelo terminal e impede o envio de textos vazios."""
    print("=== Organizador de Tarefas e Prazos ===")
    texto = input("Cole a mensagem ou aviso desorganizado:\n> ").strip()

    if not texto:
        raise ValueError(
            "Entrada vazia não permitida. Informe um texto ou mensagem para organizar."
        )
    return texto


def preparar_solicitacao(texto_usuario: str) -> str:
    """Monta o prompt estruturado para envio ao modelo."""
    return (
        "Extraia as tarefas, prazos e informações importantes do texto abaixo. "
        "Organize a saída em tópicos claros (Tarefas, Prazos/Data e Prioridade). "
        "Se alguma data não estiver explícita, indique 'Não informado'.\n\n"
        f"Texto:\n{texto_usuario}"
    )


def chamar_modelo(api_key: str, prompt: str, modelo: str = "gemini-4-hydrogen") -> str:
    """Realiza a chamada à API do Gemini e trata falhas de rede, autenticação e serviço."""
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=modelo,
            contents=prompt,
        )
        return response.text or ""
    except errors.ClientError as exc:
        if exc.code in (400, 401, 403):
            raise PermissionError(
                "Credencial inválida ou sem permissão de acesso. Verifique sua GEMINI_API_KEY."
            ) from exc
        raise RuntimeError(
            f"Erro na requisição ao modelo (código {exc.code}). Verifique os parâmetros enviados."
        ) from exc
    except errors.ServerError as exc:
        raise ConnectionError(
            "O serviço do LLM está temporariamente indisponível ou sobrecarregado. Tente novamente em instantes."
        ) from exc
    except TimeoutError as exc:
        raise TimeoutError(
            "Tempo limite excedido ao aguardar resposta do servidor do LLM."
        ) from exc
    except Exception as exc:
        raise ConnectionError(
            "Falha de comunicação ao conectar com o serviço do LLM. Verifique sua conexão com a internet."
        ) from exc


def tratar_resposta(resposta_bruta: str) -> str:
    """Valida e limpa a resposta retornada pelo modelo."""
    resposta_limpa = resposta_bruta.strip()
    if not resposta_limpa:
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
        api_key = carregar_configuracao()
        texto_usuario = capturar_entrada()
        prompt = preparar_solicitacao(texto_usuario)
        resposta_bruta = chamar_modelo(api_key, prompt)
        resultado = tratar_resposta(resposta_bruta)
        apresentar_resultado(resultado)
    except (ValueError, PermissionError, ConnectionError, TimeoutError, RuntimeError) as erro:
        print(f"\n[Erro] {erro}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()