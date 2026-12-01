"""Leitura e escrita de legendas: SRT, texto corrido e Markdown com marcas de tempo."""
import re
from pathlib import Path


def seg_para_srt(seg: float) -> str:
    ms_total = int(round(max(seg, 0) * 1000))
    h, resto = divmod(ms_total, 3_600_000)
    m, resto = divmod(resto, 60_000)
    s, ms = divmod(resto, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def seg_para_relogio(seg: float) -> str:
    return seg_para_srt(seg)[:8]


def srt_para_seg(ts: str) -> float:
    ts = ts.strip().replace(".", ",")
    hms, ms = ts.split(",")
    h, m, s = (int(x) for x in hms.split(":"))
    return h * 3600 + m * 60 + s + int(ms) / 1000


def ler_srt(caminho) -> list:
    """Devolve lista de dicts {numero, inicio, fim, texto}."""
    conteudo = Path(caminho).read_text(encoding="utf-8-sig")
    legendas = []
    for bloco in re.split(r"\n\s*\n", conteudo.strip()):
        linhas = [l for l in bloco.strip().splitlines()]
        if len(linhas) < 2:
            continue
        idx = 1 if "-->" in linhas[1] else 0
        if "-->" not in linhas[idx]:
            continue
        ini, fim = [p.strip() for p in linhas[idx].split("-->")]
        legendas.append({"numero": len(legendas) + 1, "inicio": srt_para_seg(ini),
                         "fim": srt_para_seg(fim.split()[0]), "texto": "\n".join(linhas[idx + 1:]).strip()})
    return legendas


def escrever_srt(legendas: list, caminho) -> Path:
    partes = []
    for i, l in enumerate(legendas, 1):
        partes.append(f"{i}\n{seg_para_srt(l['inicio'])} --> {seg_para_srt(l['fim'])}\n{l['texto']}\n")
    Path(caminho).write_text("\n".join(partes), encoding="utf-8")
    return Path(caminho)


def escrever_txt(legendas: list, caminho) -> Path:
    Path(caminho).write_text("\n".join(l["texto"] for l in legendas) + "\n", encoding="utf-8")
    return Path(caminho)


def escrever_md(legendas: list, caminho, titulo: str, bloco_seg: int = 30, cabecalho: str = "") -> Path:
    """Texto corrido em parágrafos de ~bloco_seg segundos, cada um aberto pela marca [hh:mm:ss]."""
    linhas = [f"# {titulo}", ""]
    if cabecalho:
        linhas += [cabecalho, ""]
    bloco, inicio = [], None
    for l in legendas:
        if inicio is None:
            inicio = l["inicio"]
        bloco.append(l["texto"].replace("\n", " "))
        if l["fim"] - inicio >= bloco_seg:
            linhas += [f"**[{seg_para_relogio(inicio)}]** " + " ".join(bloco), ""]
            bloco, inicio = [], None
    if bloco:
        linhas += [f"**[{seg_para_relogio(inicio)}]** " + " ".join(bloco), ""]
    Path(caminho).write_text("\n".join(linhas), encoding="utf-8")
    return Path(caminho)
