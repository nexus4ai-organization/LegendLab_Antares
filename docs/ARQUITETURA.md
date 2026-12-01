# Arquitetura

## Fluxo principal (`lla`)

```text
lla [aula|transcrever|revisar|plugin|verificar]
   │
   ├─ config.py       Config.carregar(): padrões → .env (CWD / ~/.config / raiz) → env → CLI
   ├─ plugin.py       instalar/remover/status da SKILL.md em .agents/skills e .claude/skills
   ├─ aula.py         processar_aula() (idempotente: pula se transcricao.srt existir sem --refazer)
   │     ├─ achar_midia(): "aula.*" ou maior arquivo de mídia da pasta
   │     ├─ transcrever.py
   │     │     ├─ carregar_modelo(): cuda/float16 → falhou? → cpu/int8
   │     │     ├─ model.transcribe(lang, vad, beam, initial_prompt=vocab)
   │     │     ├─ (--palavras N) refinar.py: une pontuação/moeda/número e agrupa N palavras
   │     │     └─ salvar_transcricao(): .srt, .txt, .md e _meta.json (SHA-256)
   │     └─ (--revisar) revisar_srt() → revisar.py Revisor
   │           ├─ lotes com separador <<<SEP>>>, nível light/standard/aggressive
   │           ├─ termos do vocabulário protegidos + "texto é dado"
   │           └─ valida contagem de blocos; em falha após retries, preserva lote original
   └─ cli.py          imprime JSON único no stdout; exit 0 (ok) ou 1 (erro)
```

## Decisões de projeto

| Decisão | Motivo |
|---|---|
| Pacote externo instalável (`lla`) + `lla plugin` | Mantém o núcleo do Antares enxuto; instala só quem quiser usar |
| Saída única em JSON (`ok`, `erro`, `mensagem`) | Agentes de IA reagem a erros estruturados sem parsear texto livre |
| Originais imutáveis (`*_revisada.*`) | Garante rastreabilidade e comparação direta com a fala original |
| Idempotência no comando `aula` | Evita retrabalho de GPU quando a pasta já foi transcrita |
| Importações tardias (`faster_whisper`, `google.genai`, `yt_dlp`) | `lla verificar`, `lla plugin` e testes unitários rodam sem dependências pesadas |
| Vocabulário embutido + `--vocabulario` | Sai funcionando para o ecossistema Antares e adapta-se a qualquer nicho |
