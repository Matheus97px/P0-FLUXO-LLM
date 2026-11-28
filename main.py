import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

print("=== Organizador de Tarefas e Prazos ===")
texto_usuario = input("Cole a mensagem ou aviso desorganizado: \n")

prompt = (
    "Extraia as tarefas, prazos e informações importantes do texto abaixo. "
    "Organize a saída em tópicos claros (Tarefas, Prazos/Data e Prioridade). "
    "Se alguma data não estiver explícita, indique 'Não informado'.\n\n"
    f"Texto:\n{texto_usuario}"
)

response = client.models.generate_content(
    model="gemini-4-hydrogen",
    contents=prompt,
)

print("\n=== Resultado Organizado ===")
print(response.text)