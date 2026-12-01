import json
import os
from pathlib import Path

import pytest

from lla.cli import construir_parser, main


def test_parser_aceita_comandos():
    p = construir_parser()
    a = p.parse_args(["aula", "pasta", "--revisar", "--nivel", "light", "--modelo", "small", "--vocabulario", "none"])
    assert a.comando == "aula" and a.revisar and a.nivel == "light" and a.modelo == "small" and a.vocabulario == "none"


def test_parser_aceita_plugin():
    p = construir_parser()
    a = p.parse_args(["plugin", "instalar", "meu_estudio", "--alvo", "agents"])
    assert a.comando == "plugin" and a.acao_plugin == "instalar" and a.estudio == "meu_estudio" and a.alvo == "agents"


def test_verificar_nao_expoe_chave(capsys, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "segredo-de-teste-123")
    main(["verificar"])
    saida = capsys.readouterr().out
    assert "segredo-de-teste-123" not in saida
    dados = json.loads(saida)
    assert dados["itens"]["chave_gemini"] == "configurada"
    assert "executavel_lla" in dados["itens"]


def test_transcrever_arquivo_inexistente(capsys):
    assert main(["transcrever", "nao_existe.mp4"]) == 1
    assert json.loads(capsys.readouterr().out)["erro"] == "arquivo_nao_encontrado"


def test_plugin_cli_ciclo_completo(capsys, tmp_path):
    assert main(["plugin", "instalar", str(tmp_path)]) == 0
    r_inst = json.loads(capsys.readouterr().out)
    assert r_inst["ok"] and len(r_inst["destinos"]) == 2
    assert main(["plugin", "status", str(tmp_path)]) == 0
    r_st = json.loads(capsys.readouterr().out)
    assert r_st["instalacao"]["agents"]["instalada"] and r_st["instalacao"]["claude"]["instalada"]
    assert main(["plugin", "remover", str(tmp_path)]) == 0
    r_rem = json.loads(capsys.readouterr().out)
    assert r_rem["ok"] and len(r_rem["removidos"]) == 2


@pytest.mark.integracao
def test_integracao_audio_real(tmp_path):
    """Roda o faster-whisper de verdade. Defina LLA_AUDIO_TESTE=<arquivo curto em português>."""
    audio = os.environ.get("LLA_AUDIO_TESTE")
    if not audio or not Path(audio).exists():
        pytest.skip("defina LLA_AUDIO_TESTE para rodar")
    pytest.importorskip("faster_whisper")
    assert main(["transcrever", audio, "--saida", str(tmp_path), "--modelo", "small"]) == 0
    assert (tmp_path / "transcricao.md").read_text(encoding="utf-8").count("**[") >= 1
