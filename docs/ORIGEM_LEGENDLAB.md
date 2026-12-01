# Origem: relação com o LegendLab

- **Framework Antares:** ecossistema de estúdios multiagentes criado pelo **[Prof. Dr. Sandeco Macedo](https://sandeco.com.br)**.
- **LegendLab:** suíte original da **NEXUS4 AI Lab**, versão `1.0` (commit `8c73e09`).
- **LegendLab Antares (`legendlab-antares`):** derivação focada, empacotada de forma standalone e distribuída sob licença **MIT** pela **NEXUS4 AI Lab** como plugin/anexo opcional para usuários e estúdios do **Framework Antares** (sem modificar seu núcleo).

## Mapa técnico dos módulos

| Módulo | Origem | Adaptações principais |
|---|---|---|
| `lla/transcrever.py` | `transcriber.py` / `transcriber_word.py` | Idioma explícito, vocabulário (`initial_prompt`), recuo GPU→CPU, `.txt`/`.md`, `_meta.json` com SHA-256 |
| `lla/refinar.py` | `transcriber_word.py` | `refinar_palavras` e `agrupar_palavras` sem mutação da lista de entrada |
| `lla/revisar.py` | `reviewer.py` | Cliente Gemini tardio, termos protegidos, prompt defensivo, contagem de `lotes_falhos` |
| `lla/baixar.py` | Inspirado em `downloader.py` | Reescrito com verificação estrita de permissão em `origem.md`, sem cookies ou credenciais |
| `lla/srt.py` | Utilitários de SRT | Centralizado com suporte a BOM e separador `.` ou `,` (SRT/VTT) |
| `lla/plugin.py` | Novo (`v1.1.0`) | Instalação/remoção limpa da `SKILL.md` em estúdios `.agents/skills` e `.claude/skills` |
| `lla/aula.py`, `lla/cli.py`, `lla/config.py` | Novos | Pipeline em JSON, descoberta de `.env` fora da pasta fonte e vocabulário empacotado |
