# 0031. Provas de 2024 e 2025: extração, revisão humana e importação

- **Status:** Aceita
- **Data:** 2026-11-24

## Contexto
O enem.dev vai até 2023. As provas de 2024 e 2025 só existem em PDF no INEP. O formato de cada questão (texto ou print
do caderno) já está decidido (ADR 0030). Falta definir:
- como as questões chegam ao banco sem que um erro de extração passe despercebido;
- de onde vêm o gabarito, a nota TRI e o assunto.

Rodar o extrator nos quatro cadernos (Azul, 1º e 2º dias de 2024 e 2025) mostrou erros **sem aviso** que a amostra
do piloto não pegava:
- páginas de largura inteira lidas como duas colunas (linhas cortadas ao meio);
- a última letra das linhas perdida na margem direita ("da" no lugar de "das");
- citações embaralhadas ("onível … Disp" no lugar de "Disponível");
- expoentes da linha de baixo dentro da linha de cima ("mo₋₁lar").

## Decisão
- **Extração** (`scripts/importar_prova_pdf.py`), com as correções acima e mais:
  - **Páginas de largura inteira:** o extrator procura o vão vazio entre as colunas.
  - **Texto comum a várias questões** ("Texto para as Questões de 06 a 10", em 2025): entra como print no começo
    de cada uma, porque as alternativas citam as linhas numeradas.
  - **Títulos de área e a página da redação** encerram a questão anterior.
  - **Print de toda questão**, para que qualquer uma possa trocar de texto para print na revisão.
  - **Duas redes de segurança** dão aviso (e, com ele, o print): texto que atravessa o vão entre as colunas e letra
    além da margem direita. Ambas foram testadas simulando os erros antigos.
- **Revisão humana** (`scripts/revisao_prova.py`): uma página local mostra o caderno ao lado da prévia, com o
  gabarito. Para cada questão, o autor escolhe **Texto**, **Print** ou **Fora**. Cada clique grava em
  `provas/<ano>-d<dia>/revisao.json`, que é **versionado** como registro da revisão. Os PDFs e a extração ficam
  fora do git (refazem-se com os scripts).
  - **Texto bloqueado** (na página e na importação) quando o extrator não acha as alternativas A a E: no app, a
    questão ficaria sem botões.
  - **Fração, raiz ou traço desenhado:** Texto continua possível, com um lembrete para conferir esses trechos. No
    2º dia de 2024, 10 de 11 questões com esse aviso saíram desmontadas em texto.
  - A prévia de uma questão pendente mostra **o texto**, que é o que se julga. No começo ela mostrava o print das
    questões com aviso, igual ao recorte, e algumas foram marcadas como Texto sem que o texto aparecesse.
- **Conferência depois da revisão** (`scripts/conferir_revisao.py`), pedida pelo autor ("sou humano, humano erra"):
  - **Outra biblioteca lê o caderno de novo** (pypdf; a extração usa pypdfium2) e compara, letra a letra e na ordem,
    cada questão aprovada como Texto: letra, número ou trecho perdido, palavras fora de ordem, sobra no começo ou no
    fim. Com 2.622 erros simulados em questões corretas (letra, número ou trecho perdido, palavras trocadas, palavra
    partida), pegou todos.
  - **Sinais de texto desmontado:** alternativas iguais, letra de alternativa solta, caractere ilegível,
    pontuação depois de um espaço vazio.
  - **Prints:** confere se o recorte começa logo depois do cabeçalho e termina antes da próxima questão.
  - **Conferência visual:** os alarmes e todas as figuras das questões em texto (110) foram olhados ao lado do
    caderno. O que se confirmou entra como motivo escrito ("manuais"); alarme falso conferido sai da lista, com o
    porquê ("dispensadas"). Tudo fica em `provas/<ano>-d<dia>/contestacao.json`, **versionado**.
  - **Questão contestada volta a ficar pendente** até o revisor decidir de novo (a página mostra o motivo numa caixa
    roxa); a importação recusa as que não foram reavaliadas.
  - Na primeira rodada, a conferência achou 17 questões com defeito que tinham passado na revisão e levou a
    corrigir o extrator: rascunho da redação dentro da última questão do 1º dia de 2024, enfeite da margem como
    figura (22 questões) e no print (84), denominador da última alternativa cortado no print.
  - **Antes da revisão** (`--todas`, a partir de 2026): a conferência roda sobre todas as questões, e o revisor já
    vê os alertas. Só motivo novo reabre uma questão reavaliada.
- **Prova de 2026:** o PDF espaça letras ("Q U ES T Ã O 05", "A q uím ica"); os títulos se comparam sem espaços, e
  o espaço sem largura que o pdfium inventa entre letras a menos de 1 pt é ignorado (os de verdade medem 1,2 pt ou
  mais). Sem os microdados de 2026, as questões entram com gabarito, sem nota TRI e sem assunto.
- **Importação** (`scripts/importar_prova_revisada.py`):
  - **Questão pendente não entra.** A opção `--sem-revisao` existe só para testar o app, avisa na saída e não deve
    gerar o pacote de dados.
  - **Questão anulada no gabarito oficial fica fora:** 129 de 2024; 123, 132 e 174 de 2025.
  - **Imagens:** ganham o prefixo `inep<ano>-`.
  - **Fonte:** gravada como `inep`.
  - **Id da questão:** o mesmo esquema fixo (ADR 0018).
- **TRI e assunto** (`scripts/importar_tri.py`, sem mudança de método):
  - **2024:** as notas passaram para `RESULTADOS_2024.csv`. No teste, todas as questões casaram com o caderno
    oficial e a escala conferiu (erro médio de 0,03 ponto).
  - **2025:** `RESULTADOS_2025.csv` vem em Deflate64, que o `zipfile` do Python não lê. O pacote `inflate64`
    (autorizado pelo autor; só em `requirements-dev.txt`, fora do instalador) abre o arquivo. No teste, todas as
    questões casaram e a escala conferiu nas quatro áreas (erro médio de 0,02 a 0,03 ponto). Sem o pacote, o
    script avisa e 2025 fica sem nota TRI, como os anos que não conferem.

## Consequências
- O que entra no banco foi visto por uma pessoa, e a decisão fica registrada no git.
- No teste, os dois anos somaram cerca de 30 MB de imagens ao pacote de dados, que hoje tem 77 MB. Esse valor muda
  com o que a revisão mandar para print.
- Um caderno de outro ano pode ter um layout novo. As redes de segurança e o recorte lado a lado na revisão são a
  defesa, e um layout que elas não reconheçam exige ajustar o extrator.
