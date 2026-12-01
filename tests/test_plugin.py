from lla.plugin import SKILL_ORIGEM, instalar_skill, remover_skill, status_skill


def test_skill_embutida_existe_e_tem_frontmatter():
    txt = SKILL_ORIGEM.read_text(encoding="utf-8")
    assert txt.startswith("---\n") and "name: legendlab-antares" in txt


def test_instalar_e_remover_nao_afetam_outras_skills(tmp_path):
    outra = tmp_path / ".agents" / "skills" / "antares-core" / "SKILL.md"
    outra.parent.mkdir(parents=True)
    outra.write_text("# Core\n", encoding="utf-8")

    r = instalar_skill(tmp_path, alvo="ambos")
    assert r["ok"]
    assert (tmp_path / ".agents" / "skills" / "legendlab-antares" / "SKILL.md").exists()
    assert (tmp_path / ".claude" / "skills" / "legendlab-antares" / "SKILL.md").exists()

    st = status_skill(tmp_path)
    assert st["instalacao"]["agents"]["instalada"] and st["instalacao"]["claude"]["instalada"]

    rem = remover_skill(tmp_path, alvo="agents")
    assert rem["ok"] and len(rem["removidos"]) == 1
    assert not (tmp_path / ".agents" / "skills" / "legendlab-antares").exists()
    assert outra.exists()
    assert (tmp_path / ".claude" / "skills" / "legendlab-antares" / "SKILL.md").exists()


def test_estudio_inexistente(tmp_path):
    r = instalar_skill(tmp_path / "nao_existe")
    assert not r["ok"] and r["erro"] == "pasta_nao_encontrada"
