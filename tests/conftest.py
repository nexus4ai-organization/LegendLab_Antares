import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class ModeloFalso:
    """Imita o WhisperModel: devolve segmentos fixos sem carregar nada."""
    def __init__(self):
        self.chamadas = []

    def transcribe(self, caminho, **kw):
        self.chamadas.append(kw)
        palavras = [SimpleNamespace(start=0.0, end=0.5, word=" Olá"), SimpleNamespace(start=0.5, end=0.6, word=","),
                    SimpleNamespace(start=0.6, end=1.0, word=" pessoal"), SimpleNamespace(start=1.0, end=1.1, word="!")]
        segs = [SimpleNamespace(start=0.0, end=1.2, text=" Olá, pessoal!", words=palavras),
                SimpleNamespace(start=1.2, end=40.0, text=" Hoje vamos instalar o Antares com npx.", words=[]),
                SimpleNamespace(start=40.0, end=45.5, text=" Até a próxima.", words=[])]
        info = SimpleNamespace(language="pt", language_probability=0.99, duration=45.5)
        return iter(segs), info


@pytest.fixture
def modelo_falso():
    return ModeloFalso()


@pytest.fixture
def cfg(tmp_path):
    from lla.config import Config
    vocab = tmp_path / "vocab.txt"
    vocab.write_text("# comentário\nAntares\nnpx\n", encoding="utf-8")
    return Config.carregar(arquivo_env=tmp_path / "nao_existe.env", vocabulario=str(vocab))


@pytest.fixture
def pasta_aula(tmp_path):
    p = tmp_path / "2026-11-19_aula01"
    p.mkdir()
    (p / "aula.mp4").write_bytes(b"\x00" * 1024)
    return p
