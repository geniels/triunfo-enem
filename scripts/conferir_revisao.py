"""Fase 5.3: segunda opinião sobre a revisão humana (ADR 0031).

Uso:
    .venv\\Scripts\\python.exe scripts\\conferir_revisao.py <pasta da extração> <caderno.pdf>

Para cada questão revisada como "Texto", lê o caderno de novo com OUTRA biblioteca (pypdf, que não é a usada na
extração) e compara as palavras, na ordem. Também procura sinais de texto desmontado (caracteres de controle,
alternativas iguais, letra de alternativa vazada no texto...). Toda questão com sinal vai para
<pasta>/contestacao.json com o motivo; a página de revisão mostra essas questões de novo e a importação recusa as
que ainda não foram reavaliadas.
"""
from __future__ import annotations

import argparse
import difflib
import json
import logging
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revisao_prova import chave  # noqa: E402

logging.getLogger("pypdf").setLevel(logging.ERROR)  # avisos de fonte que não mudam o texto
IMAGEM = re.compile(r"!\[[^\]]*\]\([^)]*\)")
DEPOIS = re.compile(r"$|questão|questões|p?\d{6}az|abcde")  # depois de uma questão: a próxima, o rodapé (2026: "p010175az")
RUIDO = re.compile(r"(enem\d{4}|enen\d{4})+")  # marca-d'água que o pypdf lê no meio do texto
CONTROLE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f\ufffd\ue000-\uf8ff]")  # controle, caractere ilegível e área privada (símbolo sem tradução)


def palavras(s: str) -> list[str]:
    """Letras e números separados ("E₁" e "E 1" dão o mesmo), sem imagens, acentos mantidos."""
    s = unicodedata.normalize("NFKC", IMAGEM.sub(" ", s)).lower()
    return re.findall(r"[^\W\d_]+|\d+", s)


def blocos(ref: str, letras: str) -> list:
    sm = difflib.SequenceMatcher(None, ref, letras, autojunk=False)
    return [b for b in sm.get_matching_blocks() if b.size >= min(6, len(letras))]


def perdas(questao: str, ref: str, so_limites: bool = False) -> list[str]:
    """O que o caderno tem entre dois pedaços que, no nosso texto, estão juntos ("das" que virou "da", número sumido).

    Recebe a questão inteira na ordem do caderno, com a letra antes de cada alternativa, para pegar também o que se
    perde na emenda entre um parágrafo e o seguinte. Confere também o começo e o fim: antes da questão vem o
    cabeçalho "QUESTÃO NN" e depois vem a próxima (ou o rodapé). Com so_limites, só essa parte (para os prints, cujo
    recorte sai das mesmas posições).
    """
    letras = "".join(palavras(questao))
    bs = blocos(ref, letras)
    if not bs:
        return []
    # o trecho do caderno onde a questão está, projetado a partir do primeiro e do último pedaço confirmados
    inicio = max(0, bs[0].a - bs[0].b)
    fim = bs[-1].a + bs[-1].size + (len(letras) - bs[-1].b - bs[-1].size)
    janela = ref[inicio: fim + 3]
    ops = difflib.SequenceMatcher(None, janela, letras, autojunk=False).get_opcodes()
    achados = []
    if bs[-1].b + bs[-1].size == len(letras) and not DEPOIS.match(ref[fim:]):  # "Pantanal." que virou "Pantana."
        achados.append(f"depois do fim da questão o caderno continua com “{ref[fim: fim + 15]}”")
    if not re.search(r"questão\d{1,3}$", ref[max(0, inicio - 30): inicio]):  # antes vem o cabeçalho "QUESTÃO NN"
        achados.append(f"antes do começo da questão o caderno tem “{ref[max(0, inicio - 30): inicio]}”")
    if so_limites:
        return achados
    for k, (op, i1, i2, j1, j2) in enumerate(ops):
        if op in ("delete", "replace") and 0 < k < len(ops) - 1 and i2 - i1 <= 60 and not RUIDO.fullmatch(janela[i1:i2]):
            achados.append(f"falta “{janela[i1:i2]}” perto de “{letras[max(0, j1 - 12): j1 + 12]}”")
    fora_de_ordem = "".join(letras[j1:j2] for op, _, _, j1, j2 in ops if op in ("insert", "replace"))
    if fora_de_ordem and not achados:  # a comparação não é conclusiva aqui: precisa de olho humano
        achados.append(f"as duas leituras não seguem a mesma ordem (“{fora_de_ordem[:40]}”): conferir com o caderno")
    return achados


def diferencas(trechos: list[str], ref: str) -> list[str]:
    """Pedaços dos nossos trechos que a outra leitura não tem nessa ordem.

    Cada trecho (parágrafo, enunciado, alternativa) é comparado sozinho, porque a outra biblioteca pode ler os blocos
    da página em outra ordem. A comparação é letra a letra, sem espaços (o pypdf parte palavras: "cri ar"). Só conta
    como confirmada uma sequência de 6 letras seguidas (ou o trecho inteiro, se for menor): assim "d Q d R" não passa
    por ter "d", "Q" e "R" soltos em algum lugar da página.
    """
    sobras = []
    for trecho in trechos:
        nossas = palavras(trecho)
        letras = "".join(nossas)
        if not letras:
            continue
        dona = [i for i, p in enumerate(nossas) for _ in p]  # de que palavra é cada letra
        coberta = [False] * len(letras)
        for b in blocos(ref, letras):
            coberta[b.b: b.b + b.size] = [True] * b.size
        falta = {dona[j] for j, ok in enumerate(coberta) if not ok}  # palavra confirmada só com todas as letras
        pedaco = []
        for i, p in enumerate(nossas + [""]):
            if i in falta:
                pedaco.append(p)
            elif pedaco:
                sobras.append(" ".join(pedaco))
                pedaco = []
    return sobras


def inteira(q: dict) -> str:
    return " ".join([q["prefixo"], q["contexto"], q["introducao"]] + [f"{a['letra']} {a['texto']}" for a in q["alternativas"]])


def sinais(q: dict) -> list[str]:
    """Sinais de texto desmontado que não dependem da comparação."""
    alts = [a["texto"].strip() for a in q["alternativas"]]
    tudo = " ".join([q["prefixo"], q["contexto"], q["introducao"]] + alts)
    motivos = []
    if CONTROLE.search(tudo):
        motivos.append("caracteres estranhos no texto (símbolo que não foi lido)")
    if all(alts) and len({re.sub(r"\s+", "", a) for a in alts}) < len(alts):  # "<", ">" e "AABB"/"aabb" contam
        motivos.append("alternativas com o mesmo texto (fração ou símbolo perdido?)")
    if any(not a for a in alts):
        motivos.append("alternativa vazia")
    for a, outra in zip(q["alternativas"], alts):
        if re.match(r"[A-E] ", outra) and not re.match(r"[A-E] [a-záéíóú]", outra):
            motivos.append(f"alternativa {a['letra']} começa com outra letra solta ('{outra[:12]}')")
    if re.search(r"\s[.,;](\s|$)|(?<!\d)\s:(\s|$)", IMAGEM.sub("", tudo)):  # "1 : 200" é escala
        motivos.append("pontuação depois de um espaço vazio (fórmula ou número sumido?)")
    return motivos


def conferir(pasta: Path, caderno: Path, todas: bool = False) -> dict:
    arq = pasta / "revisao.json"
    revisao = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    paginas = [p.extract_text() or "" for p in PdfReader(caderno).pages]
    itens = {}
    for q in json.loads((pasta / "questoes.json").read_text(encoding="utf-8")):
        k = chave(q)
        decisao = revisao.get(k, {}).get("decisao") or ("texto" if todas else None)  # antes da revisão: tudo como texto
        pagina = " ".join(paginas[q["pagina"] - 1: q["pagina"] + 1])  # a questão pode seguir na página seguinte
        ref = "".join(palavras(re.sub(r"-\s*\n\s*", "", pagina)))  # hífen no fim da linha
        if decisao == "print":  # o print é o próprio caderno, mas o recorte pode ter deixado parte de fora
            if cortes := perdas(inteira(q), ref, so_limites=True):
                itens[k] = ["o recorte pode ter deixado parte da questão de fora: " + " · ".join(cortes)]
            continue
        if decisao != "texto":
            continue  # fora não entra; pendente a importação já recusa
        motivos = sinais(q)
        trechos = q["contexto"].split("\n\n") + [q["introducao"]] + [a["texto"] for a in q["alternativas"]]
        sobras = diferencas(trechos, ref) + perdas(inteira(q), ref)
        if sobras:
            motivos.append("a outra leitura do caderno não confirma: " + " · ".join(f"“{s}”" for s in sobras[:6]))
        if q["avisos"]:
            motivos.append("o extrator avisou: " + "; ".join(q["avisos"]))
        if motivos:
            itens[k] = motivos
    return itens


def gravar(pasta: Path, automaticos: dict) -> dict:
    """Junta os motivos automáticos com os da conferência visual e grava.

    Escritos à mão no arquivo: "manuais" (chave -> motivos achados olhando o caderno) e "dispensadas" (chave ->
    {"motivos": os automáticos, "por que": quem olhou e o que viu}): um alarme falso conferido sai da lista enquanto
    os motivos automáticos forem os mesmos. Cada questão contestada guarda "desde": a decisão do revisor só vale se
    for posterior. Numa nova rodada, o "desde" só muda se aparecer motivo que não estava antes.
    """
    arq = pasta / "contestacao.json"
    antigo = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    manuais, dispensadas = antigo.get("manuais", {}), antigo.get("dispensadas", {})
    agora = datetime.now().isoformat(timespec="seconds")
    itens = {}
    for k in sorted(set(automaticos) | set(manuais), key=lambda c: (int(c.split("-")[0]), c)):
        auto = [] if dispensadas.get(k, {}).get("motivos") == automaticos.get(k) else automaticos.get(k, [])
        motivos = manuais.get(k, []) + auto
        if not motivos:
            continue
        anterior = antigo.get("itens", {}).get(k, {})
        # Só motivo NOVO reabre: se a lista encolheu (a questão virou print e os alertas de texto saíram), vale a decisão
        nada_novo = anterior and set(motivos) <= set(anterior["motivos"])
        itens[k] = {"motivos": motivos, "desde": anterior["desde"] if nada_novo else agora}
    novo = {"manuais": manuais, "dispensadas": dispensadas, "itens": itens}
    arq.write_text(json.dumps(novo, ensure_ascii=False, indent=1), encoding="utf-8")
    return novo


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", type=Path)
    ap.add_argument("caderno", type=Path, help="o PDF da prova (PV), não o do gabarito")
    ap.add_argument("--todas", action="store_true",
                    help="confere também as que ainda não foram revisadas (rodar antes da revisão: o revisor já vê os alertas)")
    args = ap.parse_args()
    itens = gravar(args.pasta, conferir(args.pasta, args.caderno, args.todas))["itens"]
    for k, item in itens.items():
        print(f"{k}: " + " | ".join(item["motivos"]))
    print(f"{len(itens)} questões contestadas em {args.pasta}.")


if __name__ == "__main__":
    main()
