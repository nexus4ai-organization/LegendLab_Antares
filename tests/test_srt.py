from lla.srt import escrever_md, escrever_srt, ler_srt, seg_para_srt, srt_para_seg


def test_conversao_de_tempo_ida_e_volta():
    for s in (0, 0.5, 59.999, 3600 + 61.25):
        assert abs(srt_para_seg(seg_para_srt(s)) - s) < 0.001
    assert seg_para_srt(3723.4) == "01:02:03,400"


def test_srt_ida_e_volta(tmp_path):
    leg = [{"inicio": 0, "fim": 1.5, "texto": "Olá"}, {"inicio": 1.5, "fim": 3, "texto": "duas\nlinhas"}]
    arq = escrever_srt(leg, tmp_path / "a.srt")
    lidas = ler_srt(arq)
    assert [l["texto"] for l in lidas] == ["Olá", "duas\nlinhas"]
    assert lidas[1]["inicio"] == 1.5 and lidas[1]["numero"] == 2


def test_ler_srt_com_bom_e_vtt_ponto(tmp_path):
    arq = tmp_path / "b.srt"
    arq.write_text("\ufeff1\n00:00:01.000 --> 00:00:02.000\nTexto\n", encoding="utf-8")
    assert ler_srt(arq)[0]["inicio"] == 1.0


def test_md_agrupa_em_blocos_com_marca_de_tempo(tmp_path):
    leg = [{"inicio": i * 10, "fim": i * 10 + 10, "texto": f"frase {i}"} for i in range(7)]
    md = escrever_md(leg, tmp_path / "t.md", "Título", bloco_seg=30).read_text(encoding="utf-8")
    assert md.startswith("# Título")
    assert "**[00:00:00]** frase 0 frase 1 frase 2" in md
    assert "**[00:00:30]** frase 3 frase 4 frase 5" in md
    assert "**[00:01:00]** frase 6" in md
