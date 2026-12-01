import pytest

from lla.baixar import baixar, ler_permissao


@pytest.mark.parametrize("linha,esperado", [
    ("- Download: permitido pela plataforma", True),
    ("- Download: enviado pelo autor", True),
    ("- Download: autorizado em 2026-11-19 pelo autor", True),
    ("- Download: NÃO permitido", False),
    ("- Download: não permitido", False),
    ("- Download: <permitido pela plataforma | NÃO permitido>", False),
    ("- Download: talvez", False),
])
def test_ler_permissao(tmp_path, linha, esperado):
    (tmp_path / "origem.md").write_text(f"# Mídia\n{linha}\n", encoding="utf-8")
    assert ler_permissao(tmp_path / "origem.md")[0] is esperado


def test_sem_origem(tmp_path):
    assert ler_permissao(tmp_path / "origem.md") == (False, "origem.md não encontrado")


def test_baixar_recusa_sem_permissao(tmp_path):
    (tmp_path / "origem.md").write_text("- Download: NÃO permitido\n", encoding="utf-8")
    r = baixar("https://exemplo.invalid/video", tmp_path)
    assert r["ok"] is False and r["erro"] == "download_nao_autorizado"
