# P0 — Organizador de Tarefas e Prazos com LLM

Aplicação de linha de comando (CLI) em Python que utiliza a API do Google Gemini (`gemini-4-hydrogen`) para transformar mensagens e avisos textuais desorganizados em uma lista estruturada de tarefas, prazos e prioridades.

## Problema Escolhido e Público-Alvo

* **Problema:** Um estudante ou profissional ocupado que recebe avisos textuais desorganizados precisa transformar mensagens corridas em uma lista estruturada de ações e prazos, porque atualmente perde tempo lendo textos longos e corre o risco de esquecer datas importantes.
* **Público-alvo:** Estudantes universitários, integrantes de grupos de estudo e profissionais que recebem demandas informais por mensagens ou e-mails.

## Justificativa para o Uso de LLM

Mensagens informais variam amplamente em vocabulário, abreviações e estrutura (ex.: *"entrega ficou pra sexta às 23h59"*, *"preencher o form até amanhã"*). Regras fixas ou expressões regulares (Regex) falham diante dessa ambiguidade semântica e não conseguem inferir prioridade relativa entre múltiplas tarefas no mesmo texto. Um LLM interpreta o contexto linguístico e organiza as informações de forma consistente.

## Funcionamento da Solução

A aplicação segue um fluxo modular dividido em seis etapas com responsabilidades separadas no `main.py`:
1. `carregar_configuracao()`: lê e valida a chave de API e os parâmetros do modelo a partir do arquivo `.env`.
2. `capturar_entrada()`: lê o texto informado pelo usuário no terminal e bloqueia entradas vazias.
3. `preparar_solicitacao()`: monta o prompt estruturado solicitando a extração de tarefas, prazos e prioridades.
4. `chamar_modelo()`: envia a requisição ao Gemini via SDK `google-genai` e trata erros de autenticação, rede, timeout ou indisponibilidade.
5. `tratar_resposta()`: valida se o retorno do modelo não está vazio.
6. `apresentar_resultado()`: exibe a saída formatada no terminal.

## Limites do Projeto

* Execução exclusivamente local via terminal (sem interface web, banco de dados ou histórico persistente).
* Processamento de uma mensagem por execução, sem integração direta com aplicativos externos de mensagens ou calendários.
* Datas relativas (como *"amanhã"* ou *"sexta-feira"*) são extraídas conforme escritas no texto, sem conversão automática para datas absolutas do calendário.

## Vídeo de Demonstração

* **Link do vídeo (YouTube - Não listado):** `[https://www.youtube.com/watch?v=mlDRZraRc9o]`

## Requisitos e Instalação

* **Python:** 3.11 ou superior (desenvolvido e testado no Python 3.13).
* **Bibliotecas principais:** `google-genai` e `python-dotenv`.

* 
Passo a passo para instalar em um ambiente limpo:

```bash
git clone [https://github.com/Matheus97px/P0-FLUXO-LLM.git](https://github.com/Matheus97px/P0-FLUXO-LLM.git)
cd P0-FLUXO-LLM

python -m venv venv
# Windows (Git Bash):
source venv/Scripts/activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt




