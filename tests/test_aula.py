import json

from lla.aula import achar_midia, processar_aula


def test_processa_aula_e_gera_saidas(cfg, pasta_aula, modelo_falso):
    r = processar_aula(pasta_aula, cfg, modelo=modelo_falso, palavras_por_legenda=2)
    assert r["ok"], r
    for nome in ("transcricao.srt", "transcricao.txt", "transcricao.md", "transcricao_meta.json",
                 "transcricao_palavras.srt", "lla_ultimo_resultado.json"):
        assert (pasta_aula / nome).exists(), nome
    kw = modelo_falso.chamadas[0]
    assert kw["language"] == "pt" and kw["vad_filter"] and "Antares" in kw["initial_prompt"]
    meta = json.loads((pasta_aula / "transcricao_meta.json").read_text(encoding="utf-8"))
    assert meta["idioma_detectado"] == "pt" and len(meta["sha256"]) == 64
    pal = (pasta_aula / "transcricao_palavras.srt").read_text(encoding="utf-8")
    assert "Olá, pessoal!" in pal
    assert "transcricao.md" in r["proximo_passo"]


def test_nao_retranscreve_sem_refazer(cfg, pasta_aula, modelo_falso):
    processar_aula(pasta_aula, cfg, modelo=modelo_falso)
    r = processar_aula(pasta_aula, cfg, modelo=modelo_falso)
    assert r["transcricao"]["pulada"] and len(modelo_falso.chamadas) == 1
    processar_aula(pasta_aula, cfg, modelo=modelo_falso, refazer=True)
    assert len(modelo_falso.chamadas) == 2


def test_idioma_auto(cfg, pasta_aula, modelo_falso):
    cfg.idioma = "auto"
    processar_aula(pasta_aula, cfg, modelo=modelo_falso)
    assert modelo_falso.chamadas[0]["language"] is None


def test_sem_midia_sugere_notas_quando_presentes(cfg, tmp_path):
    (tmp_path / "anotacoes.md").write_text("x", encoding="utf-8")
    r = processar_aula(tmp_path, cfg)
    assert r["erro"] == "sem_midia" and "anotacoes.md" in r["mensagem"]


def test_achar_midia_prefere_aula(tmp_path):
    (tmp_path / "grande.mp3").write_bytes(b"0" * 5000)
    (tmp_path / "aula.m4a").write_bytes(b"0" * 10)
    assert achar_midia(tmp_path).name == "aula.m4a"


def test_pasta_inexistente(cfg, tmp_path):
    assert processar_aula(tmp_path / "nada", cfg)["erro"] == "pasta_nao_encontrada"
