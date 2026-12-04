def ler_automato(caminho):
    estados = []
    alfabeto = []
    inicial = ""
    finais = []
    transicoes = {}  # Dicionário: (estado de origem, simbolo) -> estado de destino

    with open(caminho, encoding="utf-8") as f:
        for n, linha in enumerate(f, 1):
            linha = linha.strip()
            # Ignora linhas em branco ou comentários iniciados com '#'
            if linha == "" or linha.startswith("#"):
                continue

            # Leitura do cabeçalho (4 primeiras linhas)
            if linha.startswith("estados:"):
                estados = linha.split(":", 1)[1].split()
            elif linha.startswith("alfabeto:"):
                alfabeto = linha.split(":", 1)[1].split()
            elif linha.startswith("inicial:"):
                inicial = linha.split(":", 1)[1].strip()
            elif linha.startswith("finais:"):
                finais = linha.split(":", 1)[1].split()
            else:
                # Leitura das regras de transição: origem símbolo destino
                partes = linha.split()
                if len(partes) != 3:
                    raise ValueError(f"linha {n}: use 'origem simbolo destino'")
                origem, simbolo, destino = partes

                # Garante determinismo (AFD não pode ter duas transições iguais)
                if (origem, simbolo) in transicoes:
                    raise ValueError(f"linha {n}: transição repetida ({origem}, {simbolo}) — não é determinístico")
                transicoes[(origem, simbolo)] = destino

    # Validações estruturais básicas
    if len(estados) == 0 or len(alfabeto) == 0 or inicial == "":
        raise ValueError("faltou definir estados, alfabeto ou inicial no arquivo")
    if inicial not in estados:
        raise ValueError(f"o estado inicial {inicial} não está na lista de estados")
    for e in finais:
        if e not in estados:
            raise ValueError(f"o estado final {e} não está na lista de estados")

    for (origem, simbolo), destino in transicoes.items():
        if origem not in estados or destino not in estados:
            raise ValueError(f"transição com estado desconhecido: {origem} {simbolo} {destino}")
        if simbolo not in alfabeto:
            raise ValueError(f"símbolo {simbolo} não pertence ao alfabeto definido.")

    # Nota: Não exigimos aqui que o AFD já venha completo, pois o Passo 0
    # do algoritmo de minimização completa o AFD automaticamente caso falte transição.
    return estados, alfabeto, inicial, finais, transicoes

def imprimir_automato(estados, alfabeto, inicial, finais, transicoes):
    # imprime o autômato no mesmo formato do arquivo de entrada
    print("estados:", " ".join(estados))
    print("alfabeto:", " ".join(alfabeto))
    print("inicial:", inicial)
    print("finais:", " ".join(finais))
    for e in estados:
        for s in alfabeto:
            # Verifica se a transição existe (após o Passo 5, transições para estados
            # inválidos/mortos removidos deixam de existir)
            if (e, s) in transicoes:
                print(f"  {e} {s} {transicoes[(e, s)]}")

def testar_cadeia(alfabeto, inicial, finais, transicoes, cadeia):
    """
    Simula a função programa estendida d^(inicial, cadeia) para verificar
    se a cadeia é aceita ou recusada pelo AFD.
    """
    atual = inicial
    for simbolo in cadeia:
        if simbolo not in alfabeto:
            return False, f"símbolo {simbolo} não pertence ao alfabeto"
        if (atual, simbolo) not in transicoes:
            return False, f"máquina parou em {atual} (sem transição com {simbolo})"
        atual = transicoes[(atual, simbolo)]

    aceita = atual in finais
    return aceita, atual