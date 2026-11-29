---

### 2. Crie o arquivo `RELATORIO_EXECUCAO.md` na raiz do projeto

Este arquivo já registra toda a sua jornada real (incluindo os erros reais que você enfrentou com `404` e `503` e o bloqueio de segurança do GitHub):

```markdown
# Relatório de Execução — P0 (Primeiro Fluxo com LLM)

## 1. Evolução por Nível

* **Nível Básico (`p0-basico`):** Implementação do fluxo mínimo funcional em `main.py` utilizando o SDK `google-genai`, leitura de credencial via `.env` com `python-dotenv`, entrada textual pelo terminal e saída formatada.
* **Nível Intermediário (`p0-intermediario`):** Refatoração do código em 6 funções com responsabilidades isoladas (`carregar_configuracao`, `capturar_entrada`, `preparar_solicitacao`, `chamar_modelo`, `tratar_resposta`, `apresentar_resultado`), bloqueio de entradas vazias, tratamento amigável de exceções de autenticação, indisponibilidade e rede, criação do `.env.example` e integração via Pull Request.
* **Nível Avançado (`p0-avancado`):** Externalização dos parâmetros do modelo (`GEMINI_MODEL`, `GEMINI_TEMPERATURE`, `GEMINI_MAX_TOKENS`) para variáveis de ambiente, adição de logs seguros com o módulo `logging` (sem exposição de chaves ou conteúdo sensível), criação de testes unitários automatizados em `tests/test_fluxo.py` sem chamada externa e validação em ambiente virtual limpo.

## 2. Decisões Principais

1. **Escolha do provedor e modelo (`gemini-4-hydrogen` via SDK `google-genai`):**
   * *Alternativa considerada:* Uso da LLM institucional no ambiente Devel via Docker e interface Gradio.
   * *Justificativa:* O enunciado prioriza execução local via terminal. Utilizar a API do Gemini permitiu execução direta no terminal sem necessidade de empacotamento Docker, além de possibilitar testes reais de autenticação (chave ausente e chave inválida).
2. **Separação em funções puras e tratamento centralizado de erros:**
   * *Alternativa considerada:* Manter toda a lógica sequencial no escopo global com `try/except` genérico.
   * *Justificativa:* Isolar captura de entrada, configuração, montagem de prompt, chamada à API e tratamento de resposta facilita a leitura, permite testar cada etapa isoladamente sem chamadas de rede e evita exibir tracebacks técnicos ao usuário final.
3. **Uso de `unittest` nativo do Python para testes locais:**
   * *Alternativa considerada:* Instalação de frameworks externos como `pytest`.
   * *Justificativa:* Utilizar o módulo `unittest` da biblioteca padrão evita adicionar dependências extras ao `requirements.txt` e garante execução imediata em qualquer ambiente limpo.

## 3. Testes e Resultados

| Teste | Tipo | Entrada ou Situação | Resultado Esperado | Resultado Obtido |
| :--- | :--- | :--- | :--- | :--- |
| Extração com texto válido | Real (API) | Aviso informal sobre trabalho de estatística e formulário | Lista estruturada com tarefas, prazos e prioridades | Sucesso: tópicos organizados corretamente |
| Texto sem tarefas | Real (API) | Palavra `"teste"` | Indicação clara de que não há tarefas identificadas | Sucesso: modelo informou ausência de demandas |
| Entrada vazia | Real / Unitário | Pressionar Enter sem texto | Bloqueio do envio com mensagem explicativa | Sucesso: `[Erro] Entrada vazia não permitida...` |
| Credencial ausente | Real / Unitário | `GEMINI_API_KEY` vazia no `.env` | Encerramento controlado sem expor segredos | Sucesso: `[Erro] Chave de API não encontrada...` |
| Credencial inválida | Real (API) | `GEMINI_API_KEY=chave_invalida_123` | Tratamento de erro HTTP 400/403 com mensagem clara | Sucesso: `[Erro] Credencial inválida ou sem permissão...` |
| Lógica local isolada | Simulado (Unitário) | Execução de `python -m unittest discover -s tests` | 5 testes aprovados sem chamadas externas à API | Sucesso: `Ran 5 tests in 0.005s - OK` |

## 4. Falhas e Limitações Encontradas

1. **Indisponibilidade temporária do modelo (`503 UNAVAILABLE`) e modelo descontinuado (`404 NOT_FOUND`):**
   * *O que aconteceu:* Durante os testes iniciais no Nível Básico, o modelo `gemini-2.5-flash` retornou `404 NOT_FOUND` por indisponibilidade para novos usuários, e `gemini-3.8-flash` retornou `503 UNAVAILABLE` devido a pico momentâneo de demanda.
   * *Como foi identificado e tratado:* Listamos os modelos ativos via `client.models.list()`, migramos para `gemini-4-hydrogen` e tornamos o nome do modelo configurável via `.env` (`GEMINI_MODEL`), além de tratar `errors.ServerError` com mensagem amigável.
2. **Proteção contra vazamento de credencial no `.env.example`:**
   * *O que aconteceu:* Ao preparar o Nível Intermediário, a chave de API foi inserida acidentalmente no `.env.example`.
   * *Como foi identificado e tratado:* O mecanismo *Push Protection* do GitHub bloqueou o `git push` antes que o arquivo fosse publicado. O commit foi refeito substituindo a chave pelo placeholder `sua_chave_de_api_aqui`.
3. **Limitação de datas relativas:**
   * *Por que permanece:* Como a aplicação não injeta a data atual do sistema no prompt, termos como *"amanhã"* são mantidos de forma relativa na saída.

## 5. Uso de IA no Desenvolvimento

* **Ferramenta utilizada:** Gemini (assistente de IA).
* **Tarefas delegadas:** Apoio na estruturação modular das funções do Nível Intermediário, criação dos casos de teste unitários com `unittest.mock` e revisão da estrutura do `README.md` e deste relatório.
* **Resultados aproveitados e alterações:** A estrutura base das funções e dos testes foi adaptada para o problema de organização de tarefas e ajustada para o modelo `gemini-4-hydrogen` disponível na conta.
* **Forma de verificação:** Todos os fluxos foram executados localmente no terminal (cenários reais de sucesso e erro), validados via suíte de testes unitários e testados em um ambiente virtual limpo.

## 6. Reflexão Final

* **Principal aprendizado:** Compreender que construir uma aplicação com LLM envolve muito mais do que escrever um prompt — exige isolamento de responsabilidades, proteção rigorosa de credenciais, tratamento de falhas de rede/API e documentação reproduzível.
* **Competência mais desenvolvida:** Integração segura com APIs externas (`C03`) e versionamento disciplinado com Git, branches, Pull Requests e tags (`C02`).
* **Aspecto a aprimorar:** Expandir a cobertura de testes simulados (mockando também respostas de erro da API) e injetar contexto temporal para converter prazos relativos em datas exatas.