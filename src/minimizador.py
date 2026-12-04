def completar_afd(estados, alfabeto, finais, transicoes):
    """
    Passo 0 (Slides): Completa o AFD M de entrada.
    Se algum estado não possuir transição para algum símbolo do alfabeto,
    cria um novo estado não final ('P' - poço) e aponta todas as transições
    faltantes para ele.
    """
    novos_estados = list(estados)
    novas_trans = dict(transicoes)
    faltantes = []

    for e in estados:
        for s in alfabeto:
            if (e, s) not in novas_trans:
                faltantes.append((e, s))

    # Se já está completo, não precisa criar o estado 'P'
    if not faltantes:
        return novos_estados, novas_trans, False

    # Garante um nome único caso 'P' já exista no autômato original
    estado_poco = "P"
    contador = 1
    while estado_poco in novos_estados:
        estado_poco = f"P{contador}"
        contador += 1

    novos_estados.append(estado_poco)

    # Aponta todas as transições faltantes para o estado poço
    for e, s in faltantes:
        novas_trans[(e, s)] = estado_poco

    # Adiciona laços no próprio estado poço para todo símbolo do alfabeto
    for s in alfabeto:
        novas_trans[(estado_poco, s)] = estado_poco

    return novos_estados, novas_trans, True


def remover_invalidos(estados, alfabeto, inicial, finais, transicoes):
    """
    Passo 5 (Slides): Remove os estados inválidos de um AFD.
    Conforme definição dos slides, um estado p é inválido se:
      1) Não é alcançável a partir do estado inicial; OU
      2) A partir de p não é possível alcançar nenhum estado final (estado morto/poço).
    """
    # 1. Busca em largura (BFS) a partir do inicial -> encontra alcançáveis
    alcancaveis = {inicial}
    fila = [inicial]
    while fila:
        atual = fila.pop(0)
        for s in alfabeto:
            if (atual, s) in transicoes:
                destino = transicoes[(atual, s)]
                if destino not in alcancaveis:
                    alcancaveis.add(destino)
                    fila.append(destino)

    # 2. Busca reversa a partir dos estados finais -> encontra quem chega a um final
    chegam_em_final = set(finais)
    fila_reversa = list(finais)
    while fila_reversa:
        alvo = fila_reversa.pop(0)
        for (origem, s), destino in transicoes.items():
            if destino == alvo and origem not in chegam_em_final:
                chegam_em_final.add(origem)
                fila_reversa.append(origem)

    # Estados válidos são os que satisfazem AMBAS as condições
    validos = [e for e in estados if e in alcancaveis and e in chegam_em_final]

    # Caso especial: linguagem vazia (nenhum estado final alcançável).
    # Mantém apenas o estado inicial para que o conjunto de estados K não fique vazio.
    if not validos:
        validos = [inicial]

    novos_finais = [e for e in finais if e in validos]
    novas_trans = {}
    for (origem, s), destino in transicoes.items():
        # Mantém apenas transições entre estados válidos
        if origem in validos and destino in validos:
            novas_trans[(origem, s)] = destino

    return validos, novos_finais, novas_trans


def minimizar(estados, alfabeto, inicial, finais, transicoes):
    """
    Executa o algoritmo completo de Minimização de AFD (Passos 0 a 6).
    """
    print("\n--- Passo a Passo da Minimização ---")

    # Passo 0: Completar o AFD M de entrada
    estados, transicoes, foi_completado = completar_afd(estados, alfabeto, finais, transicoes)
    if foi_completado:
        print(f"[Passo 0] AFD incompleto: adicionado estado não final '{estados[-1]}' para transições faltantes.")
    else:
        print("[Passo 0] AFD já está completo.")

    n = len(estados)
    marcados = set()  # Guarda pares ordenados (i, j) com i < j de estados não equivalentes

    # Passo 1: Propriedade 1 — um estado final e um não final não são equivalentes
    for i in range(n):
        for j in range(i + 1, n):
            if (estados[i] in finais) != (estados[j] in finais):
                marcados.add((i, j))
    print(f"[Passo 1] Pares marcados (final vs não final): {len(marcados)} par(es).")

    # Passos 2 e 3: Propriedade 2 — distinguibilidade se propaga para trás até estabilizar
    iteracao = 0
    mudou = True
    while mudou:
        mudou = False
        iteracao += 1
        novos_na_rodada = 0
        for i in range(n):
            for j in range(i + 1, n):
                if (i, j) in marcados:
                    continue
                p = estados[i]
                q = estados[j]
                for s in alfabeto:
                    dp = transicoes[(p, s)]
                    dq = transicoes[(q, s)]
                    if dp != dq:
                        idx_p = estados.index(dp)
                        idx_q = estados.index(dq)
                        par_dest = (min(idx_p, idx_q), max(idx_p, idx_q))
                        if par_dest in marcados:
                            marcados.add((i, j))
                            mudou = True
                            novos_na_rodada += 1
                            break
        print(f"[Passos 2-3] Iteração {iteracao}: {novos_na_rodada} novo(s) par(es) marcado(s).")

    # Passo 4: Montar o novo AFD M', reunindo os estados equivalentes (não marcados)
    visitados = [False] * n
    classes = []  # Lista de listas com os grupos de estados equivalentes
    mapa_classe = {}  # estado_original -> nome_do_estado_agrupado

    for i in range(n):
        if visitados[i]:
            continue
        grupo = [estados[i]]
        visitados[i] = True
        for j in range(i + 1, n):
            if not visitados[j] and (i, j) not in marcados:
                grupo.append(estados[j])
                visitados[j] = True
        classes.append(grupo)
        nome_grupo = ",".join(grupo)  # Ex.: "2,3" ou "1,3,5" como nos slides
        for membro in grupo:
            mapa_classe[membro] = nome_grupo

    print("[Passo 4] Classes de equivalência reunidas:", [",".join(g) for g in classes])

    m_estados = [",".join(g) for g in classes]
    m_inicial = mapa_classe[inicial]
    m_finais = []
    for g in classes:
        nome_g = ",".join(g)
        if any(e in finais for e in g):
            m_finais.append(nome_g)

    m_trans = {}
    for g in classes:
        representante = g[0]  # Como são equivalentes, todos vão para a mesma classe
        nome_origem = ",".join(g)
        for s in alfabeto:
            destino_orig = transicoes[(representante, s)]
            m_trans[(nome_origem, s)] = mapa_classe[destino_orig]

    # Passo 5: Remover os estados inválidos do AFD M' (inalcançáveis ou sem caminho até final)
    antes_p5 = len(m_estados)
    m_estados, m_finais, m_trans = remover_invalidos(
        m_estados, alfabeto, m_inicial, m_finais, m_trans
    )
    removidos = antes_p5 - len(m_estados)
    print(f"[Passo 5] Estados inválidos removidos de M': {removidos}.")
    print("[Passo 6] Retornando AFD mínimo M'.")

    return m_estados, m_inicial, m_finais, m_trans