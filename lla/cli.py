"""Linha de comando do LegendLab Antares. Toda saída final é um JSON {"ok": true|false, ...}."""
import argparse
import json
import shutil
import sys
from pathlib import Path

from . import BASE_LEGENDLAB, __version__
from .config import Config, descobrir_arquivo_env


def _cfg(a) -> Config:
    return Config.carregar(
        whisper_model=getattr(a, "modelo", None),
        whisper_device=getattr(a, "dispositivo", None),
        idioma=getattr(a, "idioma", None),
        vocabulario=getattr(a, "vocabulario", None),
        revisor_nivel=getattr(a, "nivel", None),
    )


def cmd_aula(a):
    from .aula import processar_aula
    return processar_aula(Path(a.pasta), _cfg(a), revisar=a.revisar, refazer=a.refazer, palavras_por_legenda=a.palavras)


def cmd_transcrever(a):
    from .transcrever import salvar_transcricao, transcrever_arquivo
    midia = Path(a.arquivo)
    if not midia.exists():
        return {"ok": False, "erro": "arquivo_nao_encontrado", "arquivo": str(midia)}
    cfg = _cfg(a)
    leg, pal, dados = transcrever_arquivo(midia, cfg, palavras_por_legenda=a.palavras)
    saidas = salvar_transcricao(leg, pal, dados, Path(a.saida) if a.saida else midia.parent,
                                prefixo=a.prefixo or "transcricao", bloco_md_seg=cfg.bloco_md_seg)
    return {"ok": True, **{k: dados[k] for k in ("modelo", "dispositivo", "idioma_detectado", "duracao_audio", "tempo_gasto")},
            "saidas": saidas}


def cmd_revisar(a):
    from .aula import revisar_srt
    srt = Path(a.srt)
    if not srt.exists():
        return {"ok": False, "erro": "arquivo_nao_encontrado", "arquivo": str(srt)}
    return revisar_srt(srt, _cfg(a))


def cmd_baixar(a):
    from .baixar import baixar
    return baixar(a.url, Path(a.pasta), altura_max=a.altura, so_audio=a.audio)


def cmd_plugin(a):
    from .plugin import instalar_skill, remover_skill, status_skill
    estudio = Path(a.estudio)
    if a.acao_plugin == "instalar":
        return instalar_skill(estudio, alvo=a.alvo)
    if a.acao_plugin == "remover":
        return remover_skill(estudio, alvo=a.alvo)
    return status_skill(estudio)


def cmd_verificar(a):
    cfg = Config.carregar()
    env_ativo = descobrir_arquivo_env()
    itens = {}
    for mod, nome in (("faster_whisper", "faster-whisper"), ("av", "av"), ("google.genai", "google-genai"), ("yt_dlp", "yt-dlp")):
        try:
            m = __import__(mod, fromlist=["x"])
            itens[nome] = getattr(m, "__version__", "ok")
        except Exception as e:
            itens[nome] = f"FALTA ({type(e).__name__})"
    try:
        import av
        maior = int(str(av.__version__).split(".")[0])
        if maior >= 18:
            itens["av"] += "  <- INCOMPATIVEL: python -m pip install \"av>=11,<18\""
    except Exception:
        pass
    try:
        import ctranslate2
        itens["gpu_cuda"] = f"{ctranslate2.get_cuda_device_count()} dispositivo(s)"
    except Exception:
        itens["gpu_cuda"] = "indisponível"
    itens["executavel_lla"] = shutil.which("lla") or "não encontrado no PATH"
    itens["ffmpeg (opcional)"] = shutil.which("ffmpeg") or "não encontrado"
    itens[".env"] = str(env_ativo) if env_ativo else "ausente (usa padrões; crie .env ou ~/.config/legendlab-antares/.env)"
    itens["chave_gemini"] = "configurada" if cfg.tem_chave_gemini() else "não configurada (revisão indisponível)"
    itens["vocabulario"] = f"{len(cfg.termos_vocabulario())} termos"
    essenciais_ok = not str(itens["faster-whisper"]).startswith("FALTA") and "INCOMPATIVEL" not in str(itens["av"])
    return {"ok": essenciais_ok, "versao": __version__, "base": BASE_LEGENDLAB,
            "config": {"modelo": cfg.whisper_model, "dispositivo": cfg.whisper_device, "idioma": cfg.idioma,
                       "revisor": f"{cfg.revisor_modelo} / {cfg.revisor_nivel}"},
            "itens": itens}


def construir_parser():
    p = argparse.ArgumentParser(prog="lla", description=f"LegendLab Antares {__version__}: plugin de transcrição e legendagem.")
    p.add_argument("--version", action="version", version=f"legendlab-antares {__version__} (base: {BASE_LEGENDLAB})")
    sub = p.add_subparsers(dest="comando", required=True)

    def opcoes_whisper(sp):
        sp.add_argument("--modelo", help="tiny | base | small | medium | large-v3 (padrão: .env ou medium)")
        sp.add_argument("--dispositivo", choices=["auto", "cuda", "cpu"])
        sp.add_argument("--idioma", help="código ISO (pt, en...) ou auto (padrão: pt)")
        sp.add_argument("--palavras", type=int, default=0, help="gera também legenda com N palavras por bloco (ex.: 3 p/ Shorts)")
        sp.add_argument("--vocabulario", help='arquivo de termos, "antares" (padrão) ou "none" para desligar')

    s = sub.add_parser("aula", help="processa uma pasta com mídia (transcreve e, se pedir, revisa)")
    s.add_argument("pasta")
    s.add_argument("--revisar", action="store_true", help="revisa legendas com Gemini (precisa de GOOGLE_API_KEY)")
    s.add_argument("--nivel", choices=["light", "standard", "aggressive"])
    s.add_argument("--refazer", action="store_true", help="transcreve de novo mesmo se transcricao.srt existir")
    opcoes_whisper(s)
    s.set_defaults(func=cmd_aula)

    s = sub.add_parser("transcrever", help="transcreve um arquivo de vídeo/áudio qualquer")
    s.add_argument("arquivo")
    s.add_argument("--saida", help="pasta de saída (padrão: a do arquivo)")
    s.add_argument("--prefixo", help="nome base dos arquivos (padrão: transcricao)")
    opcoes_whisper(s)
    s.set_defaults(func=cmd_transcrever)

    s = sub.add_parser("revisar", help="revisa um .srt com Gemini (gera <nome>_revisada.*)")
    s.add_argument("srt")
    s.add_argument("--nivel", choices=["light", "standard", "aggressive"])
    s.add_argument("--idioma")
    s.add_argument("--vocabulario", help='arquivo de termos protegidos, "antares" ou "none"')
    s.set_defaults(func=cmd_revisar)

    s = sub.add_parser("baixar", help="baixa mídia com yt-dlp SE origem.md registrar permissão")
    s.add_argument("url")
    s.add_argument("pasta", help="pasta de destino (precisa conter origem.md com permissão)")
    s.add_argument("--altura", type=int, default=720, help="resolução máxima (padrão 720)")
    s.add_argument("--audio", action="store_true", help="baixa só o áudio")
    s.set_defaults(func=cmd_baixar)

    s = sub.add_parser("plugin", help="instala/remove a skill do LegendLab Antares em um estúdio Antares")
    sub_p = s.add_subparsers(dest="acao_plugin", required=True)
    for nome, ajuda in (("instalar", "instala a SKILL.md no estúdio"), ("remover", "remove a SKILL.md do estúdio")):
        sp = sub_p.add_parser(nome, help=ajuda)
        sp.add_argument("estudio", nargs="?", default=".", help="pasta raiz do estúdio (padrão: diretório atual)")
        sp.add_argument("--alvo", choices=["ambos", "agents", "claude"], default="ambos",
                        help="pasta de destino (.agents/skills, .claude/skills ou ambos)")
        sp.set_defaults(func=cmd_plugin)
    sp = sub_p.add_parser("status", help="mostra se a skill está instalada no estúdio")
    sp.add_argument("estudio", nargs="?", default=".", help="pasta raiz do estúdio (padrão: diretório atual)")
    sp.set_defaults(func=cmd_plugin)

    s = sub.add_parser("verificar", help="confere dependências, GPU e configuração (sem mostrar segredos)")
    s.set_defaults(func=cmd_verificar)
    return p


def main(argv=None):
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except Exception:
            pass
    a = construir_parser().parse_args(argv)
    try:
        r = a.func(a)
    except KeyboardInterrupt:
        r = {"ok": False, "erro": "cancelado"}
    except Exception as e:
        r = {"ok": False, "erro": "falha_inesperada", "mensagem": f"{type(e).__name__}: {str(e)[:300]}"}
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r.get("ok") else 1
