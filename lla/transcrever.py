"""Transcrição local com faster-whisper (núcleo do LegendLab transcriber.py / transcriber_word.py)."""
import datetime
import hashlib
import json
import sys
import time
from pathlib import Path

from . import BASE_LEGENDLAB, __version__
from .config import VOCABULARIO_PADRAO, Config
from .refinar import agrupar_palavras, refinar_palavras
from .srt import escrever_md, escrever_srt, escrever_txt, seg_para_relogio

EXTENSOES_MIDIA = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".mp3", ".wav", ".m4a", ".flac", ".ogg", ".opus", ".aac"}


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def montar_prompt_inicial(termos: list, contexto: str = "Framework Antares") -> str:
    """Vocabulário que orienta o Whisper sobre a grafia de nomes e termos técnicos (limite prático ~200 tokens)."""
    if not termos:
        return ""
    prefixo = f"{contexto}. Termos: " if contexto else "Termos: "
    return (prefixo + ", ".join(termos))[:800]


def carregar_modelo(cfg: Config):
    """Carrega o modelo. Em 'auto' tenta GPU NVIDIA e cai para CPU se falhar. Devolve (modelo, dispositivo, compute_type)."""
    from faster_whisper import WhisperModel
    tentativas = []
    if cfg.whisper_device in ("auto", "cuda"):
        tentativas.append(("cuda", "float16" if cfg.whisper_compute_type == "auto" else cfg.whisper_compute_type))
    if cfg.whisper_device in ("auto", "cpu"):
        tentativas.append(("cpu", "int8" if cfg.whisper_compute_type in ("auto", "float16", "int8_float16") else cfg.whisper_compute_type))
    erro = None
    for dispositivo, tipo in tentativas:
        try:
            return WhisperModel(cfg.whisper_model, device=dispositivo, compute_type=tipo), dispositivo, tipo
        except Exception as e:  # GPU sem CUDA, memória insuficiente etc.
            erro = e
            print(f"[lla] {dispositivo}/{tipo} indisponível: {str(e)[:150]}", file=sys.stderr)
    raise RuntimeError(f"Não foi possível carregar o modelo '{cfg.whisper_model}': {erro}")


def transcrever_arquivo(midia: Path, cfg: Config, modelo=None, palavras_por_legenda: int = 0, progresso: bool = True):
    """Transcreve e devolve (legendas_por_segmento, legendas_por_palavra|None, info_dict)."""
    t0 = time.time()
    if modelo is None:
        modelo, dispositivo, tipo = carregar_modelo(cfg)
    else:
        dispositivo, tipo = "fornecido", "fornecido"
    idioma = None if cfg.idioma in ("", "auto") else cfg.idioma
    caminho_vocab = cfg.caminho_vocabulario()
    contexto = "Framework Antares" if caminho_vocab and caminho_vocab.resolve() == VOCABULARIO_PADRAO.resolve() else ""
    termos = cfg.termos_vocabulario()
    segmentos, info = modelo.transcribe(
        str(midia), language=idioma, beam_size=cfg.beam_size, word_timestamps=palavras_por_legenda > 0,
        vad_filter=True, vad_parameters=dict(min_silence_duration_ms=cfg.vad_min_silence_ms),
        initial_prompt=montar_prompt_inicial(termos, contexto=contexto) or None)
    legendas, palavras = [], []
    for s in segmentos:
        legendas.append({"inicio": s.start, "fim": s.end, "texto": s.text.strip()})
        if palavras_por_legenda > 0 and getattr(s, "words", None):
            palavras += [{"inicio": w.start, "fim": w.end, "texto": w.word.strip()} for w in s.words]
        if progresso:
            print(f"\r[lla] {seg_para_relogio(s.end)} / {seg_para_relogio(info.duration)}", end="", file=sys.stderr, flush=True)
    if progresso:
        print(file=sys.stderr)
    por_palavra = agrupar_palavras(refinar_palavras(palavras), palavras_por_legenda) if palavras else None
    dados = {
        "ferramenta": f"legendlab-antares {__version__} (base: {BASE_LEGENDLAB})",
        "data": datetime.datetime.now().isoformat(timespec="seconds"),
        "arquivo": midia.name, "sha256": sha256(midia),
        "modelo": cfg.whisper_model, "dispositivo": dispositivo, "compute_type": tipo,
        "idioma_pedido": cfg.idioma, "idioma_detectado": info.language,
        "confianca_idioma": round(float(info.language_probability), 4),
        "duracao_audio": seg_para_relogio(info.duration), "duracao_audio_seg": round(float(info.duration), 2),
        "tempo_gasto": seg_para_relogio(time.time() - t0), "legendas": len(legendas),
        "vocabulario": caminho_vocab.name if termos and caminho_vocab else None,
    }
    return legendas, por_palavra, dados


def salvar_transcricao(legendas: list, por_palavra, dados: dict, pasta: Path, prefixo: str = "transcricao", bloco_md_seg: int = 30) -> dict:
    """Grava .srt, .txt, .md (e _palavras.srt). Devolve os caminhos gerados."""
    pasta.mkdir(parents=True, exist_ok=True)
    cab = (f"> Gerado por {dados['ferramenta']} em {dados['data']} · modelo `{dados['modelo']}` "
           f"({dados['dispositivo']}) · idioma `{dados['idioma_detectado']}` · duração {dados['duracao_audio']}.\n"
           f"> Transcrição automática: pode conter erros. Não edite este arquivo; corrija no resumo.")
    saidas = {
        "srt": str(escrever_srt(legendas, pasta / f"{prefixo}.srt")),
        "txt": str(escrever_txt(legendas, pasta / f"{prefixo}.txt")),
        "md": str(escrever_md(legendas, pasta / f"{prefixo}.md", f"Transcrição: {dados['arquivo']}", bloco_md_seg, cab)),
    }
    if por_palavra:
        saidas["palavras_srt"] = str(escrever_srt(por_palavra, pasta / f"{prefixo}_palavras.srt"))
    (pasta / f"{prefixo}_meta.json").write_text(json.dumps({**dados, "saidas": saidas}, ensure_ascii=False, indent=2), encoding="utf-8")
    saidas["meta"] = str(pasta / f"{prefixo}_meta.json")
    return saidas
