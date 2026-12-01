# Referência da linha de comando (`lla`)

Toda execução devolve **um único JSON** no `stdout` (`{"ok": true|false, ...}`), com código de saída `0` em sucesso e `1` em falha.
*(Se `lla` não estiver no `PATH`, execute `python -m lla.cli ...`.)*

## Comandos

### `lla verificar`
Checa pacotes instalados (`faster-whisper`, compatibilidade de `av`, `google-genai`, `yt-dlp`), disponibilidade de GPU CUDA, presença do executável `lla` no `PATH`, `.env` ativo e se `GOOGLE_API_KEY` está configurada (sem expor segredos).

### `lla transcrever <arquivo>`
Transcreve qualquer áudio ou vídeo e gera `<prefixo>.srt`, `.txt`, `.md` e `_meta.json`.
- `--saida <pasta>`: pasta de destino (padrão: mesma pasta do arquivo).
- `--prefixo <nome>`: prefixo dos arquivos gerados (padrão: `transcricao`).
- `--modelo`, `--dispositivo`, `--idioma`: sobrescrevem o `.env`.
- `--palavras N`: gera também `<prefixo>_palavras.srt` agrupando `N` palavras por legenda (ideal `3` para Shorts/Reels).
- `--vocabulario <arquivo|antares|none>`: escolhe glossário customizado ou desliga o `initial_prompt`.

### `lla aula <pasta>`
Processa uma pasta em lote: localiza `aula.*` ou a maior mídia da pasta e evita retranscrever se `transcricao.srt` já existir (use `--refazer` para forçar).
- `--revisar`: roda também a revisão Gemini em sequência.
- `--nivel light|standard|aggressive`: nível da revisão.
- Aceita as mesmas opções Whisper (`--modelo`, `--dispositivo`, `--idioma`, `--palavras`, `--vocabulario`).

### `lla revisar <arquivo.srt>`
Revisa um `.srt` existente via Gemini e cria `<nome>_revisada.srt/.txt/.md` sem alterar o original nem os timestamps.
- `--nivel light|standard|aggressive`
- `--idioma <código>`
- `--vocabulario <arquivo|antares|none>`

### `lla baixar <url> <pasta>`
Baixa mídia com `yt-dlp` **somente** se `<pasta>/origem.md` contiver uma linha `Download:` registrando permissão (`permitido`, `enviado pelo autor` ou `autorizado`).
- `--altura <px>`: altura máxima de vídeo (padrão `720`).
- `--audio`: baixa apenas a faixa de áudio.

### `lla plugin <instalar|remover|status> [estudio]`
Gerencia a skill opcional `legendlab-antares` dentro de um estúdio Antares sem tocar nos arquivos do núcleo:
- `lla plugin instalar [estudio] [--alvo ambos|agents|claude]`
- `lla plugin remover [estudio] [--alvo ambos|agents|claude]`
- `lla plugin status [estudio]`

## Códigos de erro JSON

| `erro` | Comando | Ação sugerida |
|---|---|---|
| `arquivo_nao_encontrado` | `transcrever`, `revisar` | Conferir o caminho do arquivo |
| `pasta_nao_encontrada` | `aula`, `plugin` | Conferir o caminho da pasta |
| `sem_midia` | `aula` | Colocar vídeo/áudio na pasta |
| `sem_chave_gemini` | `revisar`, `aula --revisar` | Definir `GOOGLE_API_KEY` no `.env` ou ambiente |
| `download_nao_autorizado` | `baixar` | Registrar permissão válida em `origem.md` |
| `sem_yt_dlp` | `baixar` | Instalar extra `legendlab-antares[youtube]` |
| `falha_download` | `baixar` | Conferir URL, rede ou bloqueio (não contornar login/DRM) |
| `falha_inesperada` | todos | Inspecionar `mensagem` |
