# Configuração

**Ordem de prioridade:** padrão embutido < `.env` descoberto < variável de ambiente < argumento CLI.

Quando `--env` não é informado internamente, o `lla` busca `.env` automaticamente nesta ordem:
1. `./.env` (diretório de trabalho atual)
2. `~/.config/legendlab-antares/.env` (configuração global do usuário)
3. `.env` na raiz do repositório clonado (se executado de um clone editável)

> Nunca envie seu `.env` para o Git nem o sincronize em nuvem pública.

| Variável | Padrão | Opção CLI | Descrição |
|---|---|---|---|
| `WHISPER_MODEL` | `medium` | `--modelo` | `tiny`, `base`, `small`, `medium`, `large-v3` |
| `WHISPER_DEVICE` | `auto` | `--dispositivo` | `auto` (tenta CUDA e recua para CPU), `cuda`, `cpu` |
| `WHISPER_COMPUTE_TYPE` | `auto` | — | `auto` (`float16` GPU / `int8` CPU). Em GPU 4 GB com `large-v3`, use `int8_float16` |
| `TRANSCRIBER_BEAM_SIZE` | `5` | — | `1` mais rápido; `10` mais preciso |
| `TRANSCRIBER_VAD_MIN_SILENCE` | `500` | — | Milissegundos de silêncio para segmentação VAD |
| `LLA_IDIOMA` | `pt` | `--idioma` | Código ISO (`pt`, `en`, `es`...) ou `auto` |
| `LLA_VOCABULARIO` | preset `antares` | `--vocabulario` | Caminho de arquivo `.txt`, `"antares"` ou `"none"` |
| `LLA_BLOCO_MD_SEG` | `30` | — | Duração aproximada de cada bloco no `.md` |
| `GOOGLE_API_KEY` | vazio | — | Chave da Gemini API (apenas para revisão) |
| `REVIEWER_GEMINI_MODEL` | `gemini-3.5-flash-lite` | — | Modelo usado pelo revisor |
| `REVIEWER_LEVEL` | `light` | `--nivel` | `light`, `standard` ou `aggressive` |
| `REVIEWER_BATCH_SIZE` | `30` | — | Quantidade de legendas por lote |
| `REVIEWER_MAX_RETRIES` | `3` | — | Tentativas por lote em caso de contagem inválida |
| `REVIEWER_MAX_OUTPUT_TOKENS` | `16384` | — | Limite de tokens na resposta da revisão |

## Vocabulário / Glossário

O arquivo padrão `vocabulario_antares.txt` já vem embutido dentro do pacote `lla/data/`. Ele atua em dois pontos:
1. **Whisper (`initial_prompt`):** orienta a grafia de termos técnicos nos primeiros ~800 caracteres.
2. **Revisão Gemini:** lista termos protegidos que o modelo não deve traduzir nem alterar.

Para usar termos do seu canal ou projeto: crie um `.txt` com 1 termo por linha e passe `--vocabulario meu_glossario.txt` (ou defina `LLA_VOCABULARIO`).
