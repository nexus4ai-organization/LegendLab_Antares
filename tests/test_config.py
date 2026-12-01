from lla.config import VOCABULARIO_PADRAO, Config, descobrir_arquivo_env, ler_env


def test_le_env_com_comentarios_e_aspas(tmp_path):
    e = tmp_path / ".env"
    e.write_text('# x\nWHISPER_MODEL=small   # comentário\nGOOGLE_API_KEY=\nREVIEWER_LEVEL="standard"\n', encoding="utf-8")
    v = ler_env(e)
    assert v == {"WHISPER_MODEL": "small", "GOOGLE_API_KEY": "", "REVIEWER_LEVEL": "standard"}


def test_precedencia(tmp_path, monkeypatch):
    e = tmp_path / ".env"
    e.write_text("WHISPER_MODEL=small\nTRANSCRIBER_BEAM_SIZE=3\nLLA_IDIOMA=en\n", encoding="utf-8")
    monkeypatch.setenv("LLA_IDIOMA", "es")
    c = Config.carregar(arquivo_env=e, whisper_model="tiny")
    assert c.whisper_model == "tiny"
    assert c.idioma == "es"
    assert c.beam_size == 3 and isinstance(c.beam_size, int)
    assert c.revisor_nivel == "light"


def test_vocabulario_padrao_embutido_e_desligar(tmp_path):
    assert VOCABULARIO_PADRAO.exists()
    c_padrao = Config.carregar(arquivo_env=tmp_path / "vazio.env")
    assert "Antares" in c_padrao.termos_vocabulario()
    c_off = Config.carregar(arquivo_env=tmp_path / "vazio.env", vocabulario="none")
    assert c_off.termos_vocabulario() == []


def test_descobre_env_no_cwd(tmp_path):
    env_cwd = tmp_path / ".env"
    env_cwd.write_text("WHISPER_MODEL=tiny\n", encoding="utf-8")
    assert descobrir_arquivo_env(cwd=tmp_path) == env_cwd


def test_vocabulario_e_chave(cfg):
    assert cfg.termos_vocabulario() == ["Antares", "npx"]
    assert not cfg.tem_chave_gemini()
    assert "google_api_key" not in repr(cfg)
