"""Configuração: valores padrão < .env encontrado < variáveis de ambiente < argumentos da linha de comando."""
import os
from dataclasses import dataclass, field, fields
from pathlib import Path

RAIZ_PACOTE = Path(__file__).resolve().parent
RAIZ_FERRAMENTA = RAIZ_PACOTE.parent
ENV_HOME = Path.home() / ".config" / "legendlab-antares" / ".env"
VOCABULARIO_PADRAO = RAIZ_PACOTE / "data" / "vocabulario_antares.txt"
VALORES_DESLIGA_VOCAB = {"none", "vazio", "nenhum", "off", "false", "-"}


def descobrir_arquivo_env(cwd: Path | None = None) -> Path | None:
    """Procura `.env` na ordem: diretório atual -> ~/.config/legendlab-antares/.env -> raiz do clone."""
    atual = cwd or Path.cwd()
    candidatos = [atual / ".env", ENV_HOME]
    if (RAIZ_FERRAMENTA / "pyproject.toml").exists():
        candidatos.append(RAIZ_FERRAMENTA / ".env")
    for candidato in candidatos:
        if candidato.exists():
            return candidato
    return None


def ler_env(caminho: Path) -> dict:
    """Lê um arquivo .env simples (CHAVE=valor). Linhas vazias e comentários (#) são ignorados."""
    valores = {}
    if not caminho or not caminho.exists():
        return valores
    for linha in caminho.read_text(encoding="utf-8-sig").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        valor = valor.split(" #", 1)[0].strip().strip('"').strip("'")
        valores[chave.strip()] = valor
    return valores


@dataclass
class Config:
    # Transcrição (faster-whisper)
    whisper_model: str = "medium"
    whisper_device: str = "auto"          # auto | cuda | cpu
    whisper_compute_type: str = "auto"    # auto | float16 | int8_float16 | int8
    beam_size: int = 5
    vad_min_silence_ms: int = 500
    idioma: str = "pt"                    # código ISO; "auto" para detectar
    vocabulario: str = str(VOCABULARIO_PADRAO)
    bloco_md_seg: int = 30
    # Revisão (Gemini, opcional)
    google_api_key: str = field(default="", repr=False)
    revisor_modelo: str = "gemini-3.5-flash-lite"
    revisor_nivel: str = "light"          # light | standard | aggressive
    revisor_lote: int = 30
    revisor_tentativas: int = 3
    revisor_max_tokens: int = 16384

    MAPA_ENV = {
        "whisper_model": "WHISPER_MODEL",
        "whisper_device": "WHISPER_DEVICE",
        "whisper_compute_type": "WHISPER_COMPUTE_TYPE",
        "beam_size": "TRANSCRIBER_BEAM_SIZE",
        "vad_min_silence_ms": "TRANSCRIBER_VAD_MIN_SILENCE",
        "idioma": "LLA_IDIOMA",
        "vocabulario": "LLA_VOCABULARIO",
        "bloco_md_seg": "LLA_BLOCO_MD_SEG",
        "google_api_key": "GOOGLE_API_KEY",
        "revisor_modelo": "REVIEWER_GEMINI_MODEL",
        "revisor_nivel": "REVIEWER_LEVEL",
        "revisor_lote": "REVIEWER_BATCH_SIZE",
        "revisor_tentativas": "REVIEWER_MAX_RETRIES",
        "revisor_max_tokens": "REVIEWER_MAX_OUTPUT_TOKENS",
    }

    @classmethod
    def carregar(cls, arquivo_env: Path | None = None, **sobrescritas) -> "Config":
        cfg = cls()
        alvo_env = arquivo_env if arquivo_env is not None else descobrir_arquivo_env()
        env_arquivo = ler_env(alvo_env) if alvo_env else {}
        for f in fields(cls):
            nome_env = cls.MAPA_ENV.get(f.name)
            if not nome_env:
                continue
            bruto = os.environ.get(nome_env, env_arquivo.get(nome_env))
            if bruto not in (None, ""):
                setattr(cfg, f.name, f.type(bruto) if f.type in (int, str) else bruto)
        for chave, valor in sobrescritas.items():
            if valor is not None and hasattr(cfg, chave):
                setattr(cfg, chave, valor)
        if cfg.vocabulario.strip().lower() == "antares":
            cfg.vocabulario = str(VOCABULARIO_PADRAO)
        return cfg

    def caminho_vocabulario(self) -> Path | None:
        v = (self.vocabulario or "").strip()
        if not v or v.lower() in VALORES_DESLIGA_VOCAB:
            return None
        return Path(v)

    def termos_vocabulario(self) -> list:
        p = self.caminho_vocabulario()
        if not p or not p.exists():
            return []
        termos = []
        for linha in p.read_text(encoding="utf-8-sig").splitlines():
            linha = linha.strip()
            if linha and not linha.startswith("#"):
                termos.append(linha)
        return termos

    def tem_chave_gemini(self) -> bool:
        return bool(self.google_api_key)
