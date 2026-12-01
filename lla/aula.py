"""Pipeline em lote por pasta: localizar mídia, transcrever, revisar (opcional) e registrar."""
import json
from pathlib import Path

from .config import Config
from .revisar import Revisor
from .srt import escrever_md, escrever_srt, escrever_txt, ler_srt
from .transcrever import EXTENSOES_MIDIA, salvar_transcricao, transcrever_arquivo


def achar_midia(pasta: Path):
    """Prefere 'aula.*'; senão, o maior arquivo de mídia da pasta."""
    candidatos = [p for p in pasta.iterdir() if p.is_file() and p.suffix.lower() in EXTENSOES_MIDIA]
    if not candidatos:
        return None
    preferidos = [p for p in candidatos if p.stem.lower() == "aula"]
    return (preferidos or sorted(candidatos, key=lambda p: p.stat().st_size, reverse=True))[0]


def revisar_srt(srt: Path, cfg: Config, revisor=None, chamar=None) -> dict:
    """Gera <nome>_revisada.srt/.txt/.md a partir de um SRT. O original nunca é alterado."""
    legendas = ler_srt(srt)
    revisor = revisor or Revisor(cfg)
    try:
        novas, est = revisor.revisar(legendas, chamar=chamar)
    except PermissionError:
        return {"ok": False, "erro": "sem_chave_gemini",
                "mensagem": "Defina GOOGLE_API_KEY no .env ou variável de ambiente (ou rode sem --revisar)."}
    base = srt.with_name(srt.stem + "_revisada")
    cab = (f"> Revisão automática (Gemini `{cfg.revisor_modelo}`, nível `{cfg.revisor_nivel}`) de `{srt.name}`. "
           f"{est['corrigidas']} legendas corrigidas, {est['lotes_falhos']} lote(s) mantidos no original por falha.")
    saidas = {"srt": str(escrever_srt(novas, base.with_suffix(".srt"))),
              "txt": str(escrever_txt(novas, base.with_suffix(".txt"))),
              "md": str(escrever_md(novas, base.with_suffix(".md"), f"Transcrição revisada: {srt.stem}", cfg.bloco_md_seg, cab))}
    return {"ok": True, "estatisticas": est, "saidas": saidas}


def processar_aula(pasta: Path, cfg: Config, revisar: bool = False, refazer: bool = False,
                   palavras_por_legenda: int = 0, modelo=None) -> dict:
    pasta = Path(pasta)
    if not pasta.is_dir():
        return {"ok": False, "erro": "pasta_nao_encontrada", "pasta": str(pasta)}
    resultado = {"ok": True, "pasta": str(pasta)}
    srt = pasta / "transcricao.srt"
    if srt.exists() and not refazer:
        resultado["transcricao"] = {"ok": True, "pulada": True, "motivo": "transcricao.srt já existe (use --refazer)"}
    else:
        midia = achar_midia(pasta)
        if midia is None:
            nota = next((n for n in ("anotacoes.md", "notas.md") if (pasta / n).exists()), None)
            msg = "Nenhum vídeo/áudio na pasta." + (f" Use {nota} como fonte de resumo." if nota else "")
            return {"ok": False, "erro": "sem_midia", "pasta": str(pasta), "mensagem": msg}
        legendas, por_palavra, dados = transcrever_arquivo(midia, cfg, modelo=modelo, palavras_por_legenda=palavras_por_legenda)
        resultado["transcricao"] = {"ok": True, **{k: dados[k] for k in ("arquivo", "modelo", "dispositivo", "idioma_detectado",
                                                                          "duracao_audio", "tempo_gasto", "legendas")},
                                    "saidas": salvar_transcricao(legendas, por_palavra, dados, pasta, bloco_md_seg=cfg.bloco_md_seg)}
    if revisar:
        resultado["revisao"] = revisar_srt(srt, cfg)
        if not resultado["revisao"]["ok"]:
            resultado["ok"] = False
    fonte = "transcricao_revisada.md" if (pasta / "transcricao_revisada.md").exists() else "transcricao.md"
    resultado["proximo_passo"] = (f"Use '{fonte}' em '{pasta}' para resumo/estudo ou "
                                  f"'transcricao.srt' para legendas e marcas de tempo exatas.")
    (pasta / "lla_ultimo_resultado.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    return resultado
