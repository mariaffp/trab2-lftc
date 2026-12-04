# Minimização de AFD

Trabalho de Linguagens Formais e Teoria da Computação. O programa lê um AFD de um arquivo `.txt`, executa o algoritmo de minimização, exibe o autômato original e o autômato mínimo e permite testar cadeias para verificar a equivalência entre eles.

## Como rodar

Precisa apenas do Python 3 (sem bibliotecas externas). Na raiz do projeto, execute:

```bash
python src/main.py
```

O menu lista os arquivos `.txt` da pasta `exemplos/`. É possível escolher pelo número ou digitando o nome do arquivo (com ou sem `.txt`). Ao final da minimização, o programa também pergunta se você deseja testar palavras nos dois autômatos.

## Formato do arquivo

Um cabeçalho com 4 linhas e, em seguida, uma transição por linha no formato `origem simbolo destino`(linhas em branco e comentários iniciados com # são ignorados):

```
estados: q0 q1 q2 q3 q4 q5
alfabeto: a b
inicial: q0
finais: q3
q0 a q1
q0 b q2
...
```

Não é obrigatório que o AFD de entrada já esteja completo: caso algum estado não possua transição para algum símbolo do alfabeto, o algoritmo completa o autômato automaticamente no primeiro passo.

## Estrutura

- `src/automato.py`: lê o arquivo, valida a estrutura determinística do AFD, imprime o autômato e simula o reconhecimento de cadeias.
- `src/minimizador.py`: implementa o algoritmo completo de minimização (completa o AFD, aplica o preenchimento da tabela de equivalência e remove estados inválidos).
- `src/main.py`: menu interativo no terminal para selecionar os arquivos de teste e comparar o AFD original com o mínimo.
- `exemplos/`: arquivos de teste com diferentes casos.

## Como minimiza

1. Completar o AFD (Passo 0): se faltarem transições para algum símbolo do alfabeto, cria um estado não final (`P`) e direciona as transições faltantes para ele.
2. Preenchimento da tabela (Passos 1 a 3):
    - Marca inicialmente não equivalentes todos os pares compostos por um estado final e um estado não final.
    - Repete em rodadas: se um par $(p, q)$, ao ler algum símbolo, vai para um par de destinos já marcado, então $(p, q)$ também é marcado. O processo para quando uma rodada inteira termina sem marcar nenhum par novo.
3. Agrupamento de estados equivalentes (Passo 4): os pares que permaneceram sem marca são equivalentes e são fundidos em um único estado no novo autômato $M'$, concatenando seus nomes (ex.: 2,3 ou 1,3,5).
4. Remoção de estados inválidos (Passos 5 e 6): remove de $M'$ os estados inalcançáveis a partir do estado inicial e os estados mortos/poço (como o P) a partir dos quais não é possível alcançar nenhum estado final, retornando o AFD mínimo.

## Limitações

- Aceita apenas Autômatos Finitos Determinísticos (AFD); não converte nem minimiza AFND.
- Estados e símbolos são separados por espaço no arquivo .txt, portanto seus nomes não podem conter espaços.
- Caso a linguagem reconhecida pelo autômato seja vazia (nenhum estado final alcançável), o algoritmo mantém apenas o estado inicial sem transições para que o conjunto de estados não fique vazio.