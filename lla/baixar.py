"""Download de mídia com yt-dlp, SOMENTE quando a permissão estiver registrada no origem.md da pasta.

Política: baixar apenas com permissão explícita (botão da plataforma, arquivo do autor ou autorização registrada).
Nunca contornar login, DRM ou proteção. Esta ferramenta não aceita cookies nem credenciais.
"""
import re
from pathlib import Path

PERMITIDO = re.compile(r"\b(permitido|enviado pelo autor|autorizado)\b", re.I)
NEGADO = re.compile(r"\b(n[ãa]o\s+permitido|proibido|negado)\b", re.I)


def ler_permissao(origem_md: Path) -> tuple:
    """Lê a linha 'Download:' do origem.md. Devolve (permitido: bool, texto_da_linha)."""
    if not origem_md.exists():
        return False, "origem.md não encontrado"
    for linha in origem_md.read_text(encoding="utf-8-sig").splitlines():
        if re.search(r"^\s*[-*]?\s*Download\s*:", linha, re.I):
            valor = linha.split(":", 1)[1].strip()
            if "<" in valor and ">" in valor:
                return False, "linha Download ainda não preenchida"
            if NEGADO.search(valor):
                return False, valor
            return bool(PERMITIDO.search(valor)), valor
    return False, "linha 'Download:' ausente"


def baixar(url: str, pasta: Path, altura_max: int = 720, so_audio: bool = False) -> dict:
    permitido, motivo = ler_permissao(pasta / "origem.md")
    if not permitido:
        return {"ok": False, "erro": "download_nao_autorizado", "mensagem": motivo,
                "como_resolver": "Registre a permissão em origem.md (linha 'Download: permitido pela plataforma | "
                                 "enviado pelo autor | autorizado em AAAA-MM-DD por ...')."}
    try:
        import yt_dlp
    except ImportError:
        return {"ok": False, "erro": "sem_yt_dlp",
                "mensagem": 'Instale o extra youtube: python -m pip install "legendlab-antares[youtube]"'}
    formato = "bestaudio[ext=m4a]/bestaudio" if so_audio else f"bv*[height<={altura_max}]+ba/b[height<={altura_max}]"
    opcoes = {"format": formato, "outtmpl": str(pasta / "aula.%(ext)s"), "merge_output_format": None if so_audio else "mp4",
              "noplaylist": True, "quiet": True, "no_warnings": True}
    try:
        with yt_dlp.YoutubeDL(opcoes) as ydl:
            info = ydl.extract_info(url, download=True)
            arquivo = Path(ydl.prepare_filename(info))
            if not so_audio:
                arquivo = arquivo.with_suffix(".mp4")
        return {"ok": True, "arquivo": str(arquivo), "titulo": info.get("title"), "duracao_seg": info.get("duration"),
                "permissao": motivo}
    except Exception as e:
        return {"ok": False, "erro": "falha_download", "mensagem": str(e)[:300]}
