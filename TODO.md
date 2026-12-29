# Inventário Florestal — plano de fechamento

> Objetivo: terminar o inventário e as análises estatísticas restantes,
> depois parar de mexer e passar para outra coisa. O que ficar para depois
> fica registrado aqui, a conferir — projeto encerrado com consciência do
> que falta, não projeto abandonado.

## Antes de fechar (afeta o resultado)

- [ ] **Espécie em todas as parcelas (Fi = 1):** hoje `di = -log(1-Fi)` vira
      infinito, é trocado por NaN e IGA/ki saem NaN sem aviso. Dar tratamento
      explícito à espécie mais uniforme em vez de deixar buraco na tabela.
- [ ] **Não identificados somem em silêncio:** `value_counts()` e `groupby`
      descartam NaN, então N e S excluem quem não tem identificação sem
      relatório. Contar e avisar quantas linhas foram excluídas.
- [ ] **Espécies fora do `familias.json`** (hoje só 9 espécies): o `map`
      devolve NaN sem avisar. Listar as espécies sem família ao rodar.
- [ ] **Conferir o Payandeh:** `tab.var(axis=1)` usa variância amostral
      (ddof=1). Confirmar se é o que o material do prof. Agostinho define —
      com variância populacional o Pi muda.
- [ ] **Documentar a fonte das equações de volume (VT/VC):** registrar de
      onde vieram os coeficientes, para não depender da memória depois.

## Refatoração planejada

- [ ] **Classe `Parcela`** (dataclass: nome, dados, área em ha), com N, S,
      índices de diversidade e volume por hectare próprios.
      - Receber uma **cópia** do grupo (`grupo.copy()`), para não mutar o
        DataFrame pai sem perceber.
      - **Não duplicar fórmula:** a função de índices em `estatistica.py`
        recebe o `ni` como parâmetro e serve à parcela e ao inventário todo.
      - Agregação (MacGuinnes, Payandeh) e estrutura horizontal continuam no
        `InventarioFlorestal`, porque dependem de todas as parcelas juntas.

## Depois, a conferir (não trava o fechamento)

- [ ] Ordem escondida entre métodos: `floristic()` espera DAP, AB e VT já
      criados por `volume()`; chamar fora de ordem quebra com KeyError
      confuso. Proteger ou deixar a dependência explícita.
- [ ] Caminho do `familias.json` relativo à pasta de execução, não à do
      código — rodar de outra pasta quebra.
- [ ] Posições fixas na aba Amostragem (`iloc[0,0]`, `iloc[2,0]`): se a
      planilha mudar uma linha, a área amostral sai errada sem erro.
- [ ] `total_area` é calculado mas nunca usado.
- [ ] Função `density()` morta em `estatistica.py`.
- [ ] Mensagens de erro dizem "Rode floristica()", mas o método se chama
      `floristic`.
- [ ] Testes e `requirements.txt`.

## Pendência separada (privacidade)

- [ ] A planilha de trabalho saiu da versão atual do repositório, mas segue
      no histórico de commits. Decidir: repositório novo limpo só com o
      código, ou limpeza do histórico no PC com `git filter-repo`.
      (O `.gitignore` já tem `*.xlsx`; a planilha só subiu porque foi
      adicionada antes da regra.)
