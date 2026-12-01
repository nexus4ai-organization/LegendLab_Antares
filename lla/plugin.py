"""Integração opcional (plugin/skill) do LegendLab Antares em estúdios Antares."""
import shutil
from pathlib import Path

from . import __version__
from .config import RAIZ_PACOTE

SKILL_ORIGEM = RAIZ_PACOTE / "data" / "skill" / "SKILL.md"
NOME_SKILL = "legendlab-antares"
RAIZES_ALVO = {
    "agents": ".agents/skills",
    "claude": ".claude/skills",
}


def _resolver_alvos(alvo: str) -> list[str]:
    if alvo == "ambos":
        return ["agents", "claude"]
    if alvo in RAIZES_ALVO:
        return [alvo]
    raise ValueError(f"Alvo inválido: {alvo}")


def _caminho_skill(estudio: Path, chave: str) -> Path:
    return estudio / RAIZES_ALVO[chave] / NOME_SKILL / "SKILL.md"


def instalar_skill(estudio: Path, alvo: str = "ambos") -> dict:
    """Instala a SKILL.md do legendlab-antares sem alterar arquivos do núcleo Antares."""
    estudio = Path(estudio).resolve()
    if not estudio.is_dir():
        return {"ok": False, "erro": "pasta_nao_encontrada", "estudio": str(estudio)}
    if not SKILL_ORIGEM.exists():
        return {"ok": False, "erro": "skill_origem_ausente", "caminho": str(SKILL_ORIGEM)}
    conteudo = SKILL_ORIGEM.read_text(encoding="utf-8")
    destinos = []
    for chave in _resolver_alvos(alvo):
        destino = _caminho_skill(estudio, chave)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")
        destinos.append(str(destino))
    return {
        "ok": True,
        "acao": "instalado",
        "versao": __version__,
        "estudio": str(estudio),
        "skill": NOME_SKILL,
        "destinos": destinos,
    }


def remover_skill(estudio: Path, alvo: str = "ambos") -> dict:
    """Remove apenas a skill legendlab-antares das pastas de skills do estúdio."""
    estudio = Path(estudio).resolve()
    if not estudio.is_dir():
        return {"ok": False, "erro": "pasta_nao_encontrada", "estudio": str(estudio)}
    removidos = []
    for chave in _resolver_alvos(alvo):
        pasta_skill = _caminho_skill(estudio, chave).parent
        if pasta_skill.exists():
            shutil.rmtree(pasta_skill)
            removidos.append(str(pasta_skill))
    return {
        "ok": True,
        "acao": "removido",
        "estudio": str(estudio),
        "skill": NOME_SKILL,
        "removidos": removidos,
    }


def status_skill(estudio: Path) -> dict:
    """Verifica onde a skill está instalada no estúdio e se a CLI `lla` está no PATH."""
    estudio = Path(estudio).resolve()
    if not estudio.is_dir():
        return {"ok": False, "erro": "pasta_nao_encontrada", "estudio": str(estudio)}
    instalacao = {}
    for chave in ("agents", "claude"):
        arq = _caminho_skill(estudio, chave)
        instalacao[chave] = {"instalada": arq.exists(), "caminho": str(arq)}
    return {
        "ok": True,
        "versao": __version__,
        "estudio": str(estudio),
        "skill": NOME_SKILL,
        "executavel_lla": shutil.which("lla") or "não encontrado no PATH (use python -m lla.cli)",
        "instalacao": instalacao,
    }
