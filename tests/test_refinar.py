from lla.refinar import agrupar_palavras, refinar_palavras


def p(t, i=0.0, f=0.1):
    return {"inicio": i, "fim": f, "texto": t}


def test_une_pontuacao_numero_e_moeda():
    r = refinar_palavras([p("Olá", 0, 1), p(",", 1, 1.1), p("custa"), p("R$"), p("10"), p("e"), p("2"), p(".500", 2, 3)])
    assert [x["texto"] for x in r] == ["Olá,", "custa", "R$10", "e", "2.500"]
    assert r[0]["fim"] == 1.1 and r[-1]["fim"] == 3


def test_nao_altera_entrada_e_lista_vazia():
    orig = [p("a"), p(".")]
    refinar_palavras(orig)
    assert orig[0]["texto"] == "a"
    assert refinar_palavras([]) == []


def test_agrupar():
    g = agrupar_palavras([p("um", 0, 1), p("dois", 1, 2), p("três", 2, 3), p("quatro", 3, 4)], 3)
    assert [x["texto"] for x in g] == ["um dois três", "quatro"]
    assert g[0]["fim"] == 3
