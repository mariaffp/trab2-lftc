import os
from automato import ler_automato, imprimir_automato, testar_cadeia
from minimizador import minimizar


def obter_pasta_exemplos():
    """Procura a pasta 'exemplos' tanto no diretório pai quanto no diretório atual."""
    base = os.path.dirname(os.path.abspath(__file__))
    candidatos = [
        os.path.join(base, "..", "exemplos"),
        os.path.join(base, "exemplos"),
        base,
    ]
    for pasta in candidatos:
        if os.path.isdir(pasta):
            return os.path.abspath(pasta)
    return base


PASTA = obter_pasta_exemplos()


def simular_cadeias(alfabeto, orig_dados, min_dados):
    """
    Permite testar palavras nos dois autômatos (original e mínimo)
    para comprovar na apresentação que ambos reconhecem a mesma linguagem.
    """
    inicial, finais, transicoes = orig_dados
    m_inicial, m_finais, m_trans = min_dados

    print("\n--- Teste de Cadeias (Comparação Original vs. Mínimo) ---")
    print("Digite uma cadeia para testar (use 'e' ou deixe vazio para cadeia vazia ε, ou '0' para sair):")
    while True:
        entrada = input("Cadeia: ").strip()
        if entrada == "0":
            break
        cadeia = "" if entrada.lower() == "e" else entrada

        aceita_orig, info_orig = testar_cadeia(alfabeto, inicial, finais, transicoes, cadeia)
        aceita_min, info_min = testar_cadeia(alfabeto, m_inicial, m_finais, m_trans, cadeia)

        status_orig = f"ACEITA (parou em {info_orig})" if aceita_orig else f"RECUSADA ({info_orig})"
        status_min = f"ACEITA (parou em {info_min})" if aceita_min else f"RECUSADA ({info_min})"

        exibicao = "ε" if cadeia == "" else cadeia
        print(f"  Palavra '{exibicao}':")
        print(f"    -> AFD Original: {status_orig}")
        print(f"    -> AFD Mínimo:   {status_min}")


def analisar(caminho):
    try:
        estados, alfabeto, inicial, finais, transicoes = ler_automato(caminho)
    except (OSError, ValueError) as e:
        print(f"Erro ao ler arquivo: {e}")
        return

    print("\n==============================")
    print("AUTÔMATO ORIGINAL (M):")
    print("==============================")
    imprimir_automato(estados, alfabeto, inicial, finais, transicoes)

    m_estados, m_inicial, m_finais, m_trans = minimizar(
        estados, alfabeto, inicial, finais, transicoes
    )

    print("\n==============================")
    print("AUTÔMATO MÍNIMO (M'):")
    print("==============================")
    imprimir_automato(m_estados, alfabeto, m_inicial, m_finais, m_trans)
    print(f"\nResumo: {len(estados)} estado(s) -> {len(m_estados)} estado(s)")

    resp = input("\nDeseja testar cadeias neste autômato? (s/n): ").strip().lower()
    if resp == "s":
        simular_cadeias(
            alfabeto,
            (inicial, finais, transicoes),
            (m_inicial, m_finais, m_trans),
        )


def escolher_arquivo():
    arquivos = sorted(f for f in os.listdir(PASTA) if f.endswith(".txt"))

    if arquivos:
        print(f"\nArquivos .txt encontrados em {PASTA}:")
        for i, nome in enumerate(arquivos, 1):
            print(f"  {i}. {nome}")
    else:
        print(f"\nNenhum arquivo .txt encontrado em {PASTA}.")

    resp = input("Número ou nome do arquivo (Enter para voltar): ").strip()
    if not resp:
        return None
    if resp.isdigit() and 1 <= int(resp) <= len(arquivos):
        return os.path.join(PASTA, arquivos[int(resp) - 1])

    nome = resp if resp.endswith(".txt") else resp + ".txt"
    candidato = os.path.join(PASTA, nome)
    if os.path.exists(candidato):
        return candidato

    return resp


def menu():
    while True:
        print("\n=== MINIMIZAÇÃO DE AFD ===")
        print("1. Escolher um arquivo de teste")
        print("0. Sair")
        op = input("Opção: ").strip()

        if op == "0":
            break
        elif op == "1":
            caminho = escolher_arquivo()
            if caminho:
                analisar(caminho)
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()