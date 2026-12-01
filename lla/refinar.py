"""Refinador de palavras do LegendLab (transcriber_word.py): une fragmentos que o Whisper separa."""
import re

RE_NUM_PARTE = re.compile(r"^[\.,]\d+$")
RE_MOEDA = re.compile(r"^[£$€¥₹₽₩₪]|^R\$|^US\$|^A\$|^C\$")
RE_PONTUACAO = re.compile(r'^[.,!?;:¿¡«»„"]+$')


def refinar_palavras(palavras: list) -> list:
    """Recebe [{inicio, fim, texto}] por palavra e une: pontuação solta, partes de número (2 + .500) e moeda + número (R$ + 10)."""
    if not palavras:
        return []
    refinadas, atual = [], dict(palavras[0])
    for prox in palavras[1:]:
        t_prox, t_atual = prox["texto"], atual["texto"]
        if RE_PONTUACAO.match(t_prox) or (RE_NUM_PARTE.match(t_prox) and re.search(r"\d$", t_atual)) \
                or (RE_MOEDA.match(t_atual) and re.match(r"^\d", t_prox)):
            atual["texto"] = t_atual + t_prox
            atual["fim"] = prox["fim"]
        else:
            refinadas.append(atual)
            atual = dict(prox)
    refinadas.append(atual)
    return refinadas


def agrupar_palavras(palavras: list, n: int) -> list:
    """Agrupa de n em n palavras numa legenda (ex.: n=3 para Shorts/Reels)."""
    if n <= 1:
        return [dict(p) for p in palavras]
    grupos = []
    for i in range(0, len(palavras), n):
        g = palavras[i:i + n]
        grupos.append({"inicio": g[0]["inicio"], "fim": g[-1]["fim"], "texto": " ".join(p["texto"] for p in g)})
    return grupos
