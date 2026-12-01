# LegendLab Antares (`lla`)

[![Release](https://img.shields.io/github/v/release/nexus4ai-organization/legendlab_antares?label=release&color=1f6feb)](https://github.com/nexus4ai-organization/legendlab_antares/releases)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-2ea44f.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](pyproject.toml)
[![Framework Antares](https://img.shields.io/badge/ecossistema-Framework%20Antares%20(Prof.%20Sandeco)-6f42c1.svg)](https://sandeco.com.br)
[![NEXUS4 AI Lab](https://img.shields.io/badge/mantido%20por-NEXUS4%20AI%20Lab-0a2540.svg)](https://nexus4.ai)

**Plugin externo opcional para o [Framework Antares](https://sandeco.com.br)** (criado pelo **Prof. Dr. Sandeco Macedo**) — desenvolvido e mantido pela **[NEXUS4 AI Lab](https://nexus4.ai)** (São Paulo e Espírito Santo) sob licença **MIT** ([LICENSE](LICENSE)), mantendo o núcleo do Antares leve e desacoplado.

> **Homenagem:** este projeto open-source é também uma forma de gratidão ao **Prof. Dr. Sandeco Macedo**, cuja obra e generosidade abriram caminhos decisivos para a nossa jornada em IA. Leia nossa dedicatória completa em **[AGRADECIMENTOS_SANDECO.md](AGRADECIMENTOS_SANDECO.md)**.

Ele transforma vídeos e áudios em **dados estruturados para agentes de IA** (`.md` com marcas de tempo, `.txt`, `.srt` e `_meta.json`) e produz/revisa **legendas** para vídeos longos e Shorts/Reels, rodando **localmente** em GPU NVIDIA ou CPU com `faster-whisper` (sem custo de API na transcrição).

---

## Para que serve (2 usos principais)

1. **Estudo & Pesquisa (Input para Agentes):**
   - Transcreve aulas, mentorias, gravações ou vídeos autorizados de referência em texto corrido (`transcricao.md` com blocos `[hh:mm:ss]`) e `.srt`, prontos para o seu agente (Claude Code, Antigravity, Codex, Gemini CLI) resumir, indexar ou usar como matéria-prima de roteiro.
2. **Legendas para Produção Antares:**
   - Gera `.srt` padrão e legendas curtas sincronizadas por palavra (`--palavras 3` para Shorts/Reels), além de revisão opcional com **Gemini** (`light`, `standard`, `aggressive`) que protege termos técnicos e preserva 100% dos tempos originais.

---

## Instalação (sem mexer no núcleo do Antares)

Requer **Python 3.10+**.

### 1. Instalar a CLI `lla`

Via `pip` (ou `uv tool install` / `pipx`):

```bash
# Núcleo local (Whisper GPU/CPU)
python -m pip install git+https://github.com/nexus4ai-organization/legendlab_antares.git

# Com revisão por Gemini e download autorizado (yt-dlp)
python -m pip install "legendlab-antares[all] @ git+https://github.com/nexus4ai-organization/legendlab_antares.git"
```

Se estiver instalando a partir deste repositório clonado localmente:

```bash
python -m pip install -e ".[all]"
```

Verifique o ambiente (GPU, dependências e `.env`, sem exibir chaves):

```bash
lla verificar
```

### 2. (Opcional) Plugar a Skill no seu estúdio Antares

Para ensinar seu agente dentro de um estúdio Antares a usar o `lla` automaticamente (copia apenas **1 arquivo `SKILL.md`** para `.agents/skills/legendlab-antares/` e `.claude/skills/legendlab-antares/`, sem tocar em nenhum arquivo do Antares):

```bash
# Dentro da pasta raiz do seu estúdio Antares (ou passe o caminho):
lla plugin instalar

# Conferir status ou remover depois:
lla plugin status
lla plugin remover
```

---

## Uso rápido

```bash
# 1) Transcrever qualquer vídeo/áudio para Estudo ou Pesquisa
lla transcrever aula_ou_referencia.mp4

# 2) Transcrever gerando legenda curta de 3 palavras por bloco (Shorts/Reels)
lla transcrever narracao.wav --palavras 3

# 3) Usar glossário próprio do seu canal/nicho (ou desligar com "none")
lla transcrever video.mp4 --vocabulario meu_nicho.txt

# 4) Processar uma pasta completa (idempotente: pula se já existir transcricao.srt)
lla aula minha_pasta --revisar --nivel light

# 5) Revisar manualmente um .srt sem alterar o original (gera <nome>_revisada.*)
lla revisar transcricao.srt --nivel standard
```

Toda execução devolve **um JSON** (`{"ok": true|false, ...}`) na saída padrão e código de saída `0` (sucesso) ou `1` (erro).

---

## Configuração (`.env` opcional)

Copie `.env.example` para `.env` na pasta onde você trabalha ou em `~/.config/legendlab-antares/.env`.

- **Transcrição local é 100% gratuita e offline** após o primeiro download do modelo Whisper.
- A chave `GOOGLE_API_KEY` só é necessária se você usar `--revisar` ou `lla revisar`.
- Detalhes completos em [docs/CONFIGURACAO.md](docs/CONFIGURACAO.md).

---

## Documentação técnica

- [docs/REFERENCIA_CLI.md](docs/REFERENCIA_CLI.md) — todos os comandos, opções e códigos de erro JSON
- [docs/CONFIGURACAO.md](docs/CONFIGURACAO.md) — precedência de `.env`, perfis de GPU/CPU e glossário
- [docs/ARQUITETURA.md](docs/ARQUITETURA.md) — fluxo interno, garantias e pontos de extensão
- [docs/SOLUCAO_DE_PROBLEMAS.md](docs/SOLUCAO_DE_PROBLEMAS.md) — erros comuns (`av >= 18`, VRAM, CUDA) e benchmarks
- [docs/ORIGEM_LEGENDLAB.md](docs/ORIGEM_LEGENDLAB.md) — crédito e relação com o projeto base `LegendLab v1.0`
- [AGRADECIMENTOS_SANDECO.md](AGRADECIMENTOS_SANDECO.md) — dedicatória especial ao Prof. Dr. Sandeco Macedo (criador do Framework Antares)

---

## Sobre a NEXUS4 AI Lab

A **[NEXUS4 AI Lab](https://nexus4.ai)** (São Paulo e Espírito Santo) é um laboratório e camada de descoberta computacional voltado à aplicação de Inteligência Artificial em **biologia e ciências da vida** — integrando evidências, modelos computacionais, governança de dados e validação experimental em frentes como **saúde humana, biologia vegetal, ciência de proteínas, química e computação científica**.
