# Roteiro

Atualize este arquivo ao terminar cada etapa. É o primeiro lugar para retomar o trabalho.

## Onde estamos (2026-11-10)

**Fase 1 concluída**, programa renomeado para **TRIunfo** (ADR 0007), aba **Guia da prova** pronta (regras do
Edital nº 64/2026, gestão de tempo e modelo de estudo), **sincronizável** em Configurações (ADR 0008). Revisão de código feita (agent-skills + ponytail).
Aparência: tema claro, escuro ou automático e 4 cores de destaque, com engrenagem de Configurações no topo.
**Fase 3 em andamento:** 3.1 (escrever) e 3.2 (autoavaliar) prontas (ADR 0009).
**Fase 2 concluída** (versão 0.4.0): simulado, nota TRI, revisão espaçada e plano de estudos (ADR 0013 a 0016).
**Instalador da edição Estudante pronto** (versão 0.4.1, ADR 0017).
Progresso do aluno separado do banco de questões, com ids fixos (versão 0.4.2, ADR 0018).
Atualização em 1 clique com conferência do SHA-256 (versão 0.4.3, ADR 0019).
Versão 0.4.4: identidade visual nova (ADR 0020) chega ao instalador (a 0.4.3 saiu antes dela) e uma conexão
SQLite por requisição (1º pré-requisito do modo escola).
v0.4.4 publicada. README com a assinatura pela SignPath e `PRIVACIDADE.md`, prontos para a candidatura.
**Fase 4 em andamento: modo turma** (ADR 0022). Abrir turma, entrada com nome e PIN e lista de participantes estão prontos.
Modo turma testado com outro dispositivo na rede (Firewall ok); lançado na **versão 0.5.0**. Candidatura à SignPath
enviada em 2026-11-10 (aguardando resposta; depois, seguir `docs/ASSINATURA.md`).
**Rascunho com caneta** pronto na prática e no simulado (ADR 0023): caneta, marca-texto, borracha, desfazer; com caneta, o dedo rola.
O rascunho fica salvo no `aluno.db` e volta na prática, no caderno de erros e na nova **revisão do simulado entregue**
(resposta, gabarito e rascunho de cada questão).
Rascunho e revisão do simulado publicados na **versão 0.5.1**.
**Lembrete de versão nova** na tela inicial, com consulta diária desligável (ADR 0024).
**Tablet do próprio estudante** com o mesmo progresso do PC (ADR 0025). Versão **0.5.2** (lembrete + tablet).
**Revisão geral concluída** (Partes 1 a 4, versões 0.5.3 a 0.5.6). Painel do organizador por área pronto: a lista de participantes mostra o acerto de cada pessoa em cada área.
**Fase 4 concluída** (versão 0.5.7): a turma tem tela própria (`#turma`), aberta pelo atalho "Turma" ao lado da engrenagem,
visível só no PC de quem organiza. **Fase 5 em andamento**, na ordem: 5.1 Conferir minha prova ✅ (versão 0.5.8, ADR 0028; gabaritos do ENEM 2026) ·
5.2 assunto das questões ✅ (versão 0.5.9, ADR 0029; pacote de dados `dados-2026.2`) · 5.3 provas 2024/2025 (texto dos PDFs +
microdados, com revisão humana) ✅ (versão 0.5.10, ADRs 0030 e 0031; pacote de dados `dados-2026.3`) · 5.4 Raspberry Pi (servidor fixo da turma; precisa de um aparelho para testar).
A Fase 3.3 (IA na redação) fica para depois, por decisão do autor.
**5.3: pacote `dados-2026.3` publicado** (2026-12-01, ADR 0031; o workflow já gera o instalador com ele, 116 MB).
366 questões de 2024 e 2025 importadas (316 em texto, 50 como print; fora só as 4 anuladas), todas com TRI e
assunto; escala conferida nas 8 áreas. Pacote: 115 MB (antes 81 MB). O autor revisou e reavaliou as contestadas
nos quatro cadernos. A conferência (`conferir_revisao.py`: outra leitura do
caderno + conferência visual) contestou 17 questões e levou a corrigir o extrator (rascunho da redação, enfeite da
margem em figuras e prints, denominador cortado no print). Antes (2026-11-24): os quatro cadernos
Azuis (2024 e 2025, 1º e 2º dias) estão extraídos em `provas/` (370 questões; 40 sugeridas como print). Rodar os
quatro cadernos achou e corrigiu erros sem aviso que o piloto não via: páginas de largura inteira, última letra
perdida na margem, citações embaralhadas e expoentes na linha errada, agora com redes de segurança. O teste completo
num banco de cópia confirmou o caminho: importação, app (print a 390 px e no tema escuro, texto comum das questões
06 a 10 de 2025) e TRI de 2024 e 2025 com a escala conferida (2025 lido com o `inflate64`, por causa do Deflate64).
**Versão 0.5.10 publicada** (2026-12-01): as provas de 2024 e 2025 chegam aos estudantes.
**SignPath recusou** (2026-12-01): pedem evidência de uso (números no GitHub, comentários). O instalador segue sem
assinatura; tentar de novo quando houver uso, ou outra via (ver a conversa de 2026-12-01).
**5.5 prova de 2026 em andamento** (2026-12-01, ADR 0031): cadernos extraídos em `provas/2026-d1` e `2026-d2` (185
questões) e conferidos antes da revisão (`conferir_revisao.py --todas`: 11 alertas, todos no 2º dia). Sem nota TRI e
sem assunto até saírem os microdados de 2026 (fim de 2027). Ao preparar 2026 apareceram e foram corrigidos: letras
espaçadas no PDF ("Q U ES T Ã O", "A q uím ica"), "PROPOSTA DE REDAÇÃO" sem fim de bloco e lascas de texto vizinho
na borda das figuras. **Defeito publicado:** na 0.5.10, a 45 do 1º dia de 2025 (print) leva a proposta de redação
como 2ª imagem; corrigido na extração, sai na próxima versão.
**Próximo passo:** o autor revisa 2026 (`revisao_prova.py provas\2026-d1 provas\pdf\2026_GB_impresso_D1_CD1.pdf 1`)
e reavalia a 45 de 2025; depois, importar, pacote de dados e versão. 5.4 (Raspberry Pi) espera um aparelho.

## Fases

| Fase | Conteúdo | Status |
|---|---|---|
| 1 | Banco de questões 2009–2023, prática com filtros, cronômetro, motivo do erro, caderno de erros, painel | ✅ Concluída |
| 2 | 2.1 simulado por dia, tempo e numeração oficiais ✅ · 2.2 nota TRI com parâmetros oficiais, validada ✅ · 2.3 revisão espaçada (1/3/7/21 dias, fáceis primeiro) ✅ · 2.4 plano de estudos em ciclo ✅ | ✅ Concluída |
| 3 | **Redação**: 3.1 temas desde 1998, editor pautado, cronômetro, linhas, salvamento ✅ · 3.2 autoavaliação pelas 5 competências e histórico ✅ · 3.3 correção por IA opcional ⏳ | ▶️ Em andamento |
| 4 | **Modo turma** (ADR 0022): abrir turma na rede local ✅ · nome + PIN ✅ · participantes e novo PIN ✅ · painel do organizador por área ✅ · tela própria da turma ✅ | ✅ Concluída |
| 5 | **Instalador `.exe` da edição Estudante** ✅ (v0.4.1) · atualização em 1 clique ✅ · conferir minha prova ✅ · assunto das questões ✅ · provas 2024/2025 ⏳ · Raspberry Pi ⏳ | ▶️ Em andamento |

## Decisões tomadas em 2026-11-08
- **Duas edições** (ADR 0010): Estudante (zero administração) e Escola (configurada por um responsável).
- **IA na redação** (ADR 0011): local por padrão, apontando o que revisar sem dar nota; online só na edição Escola,
  com conta paga. Planos gratuitos que usam os dados para treino estão vetados (LGPD).
- **Atualizações** (ADR 0012): botão único "Verificar atualizações"; o programa avisa sobre versão nova; aplicação em
  1 clique virá com o instalador.

## Pendências anotadas
- **Assinatura digital do instalador** (antes de distribuir em escala). Caminho preparado: build no GitHub Actions
  (ADR 0021) e passo a passo em `docs/ASSINATURA.md`; falta o autor candidatar o projeto à SignPath. o Controle Inteligente de Aplicativos do
  Windows 11 bloqueou o desinstalador sem assinatura no PC de referência. Caminhos: SignPath Foundation (grátis para
  código aberto, exige build no GitHub Actions), certificado Certum Open Source (pago, pessoa física) ou certificado
  de assinatura de código ICP-Brasil de uma instituição parceira (escola, secretaria). Ver ADR 0017.
- **Medir a IA local no PC de referência** (i3-N305, 8 GB): tempo por redação, uso de memória e concordância com
  redações de nota oficial conhecida. Pré-requisito da Fase 3.3.

## Correções da revisão geral (2026-11-11): fazer TUDO, em partes
Revisão com os agentes do agent-skills (code-reviewer, security-auditor, test-engineer, web-performance-auditor) e o
`/ponytail-audit`. O autor pediu para corrigir todos os achados. Cada parte termina com testes, commit e versão.

**Parte 1: segurança e perda de dados** ✅ (versão 0.5.3, ADR 0026)
- [x] 1. Prática: `renderizarQuestao` não chama o `limparTela` anterior. O teclado de questões antigas grava respostas falsas.
- [x] 2. Ataques vindos da web contra o servidor local: CSRF (POST de outro site), DNS rebinding (leitura dos dados) e
      clickjacking. Middleware com Host permitido, Origin/`Sec-Fetch-Site` nos métodos que alteram dados, cabeçalhos
      de segurança (CSP, `X-Frame-Options`, `nosniff`, `Referrer-Policy`). Registrar em ADR.
- [x] 3. XSS no `markdown.js` com imagem e link aninhados (`![a [b](https://x) c](...)`). Reescrever sem reprocessar HTML + CSP.
- [x] 4. Força bruta do PIN: tentativas em paralelo furam a espera. Contar a tentativa de forma atômica antes do hash e
      usar a mesma mensagem para "nome não existe" e "PIN errado".
- [x] 5. `pela_turma` depende de `turma.porta()`: ao fechar a turma, um pedido pela rede vira administrador. Usar `turma.PORTAS`.
- [x] 6. Simulado: PATCH simultâneos apagam respostas (sem transação); entrega dupla duplica o histórico.
- [x] 7. Rascunho: salvar antes de carregar sobrescreve o rascunho do servidor; carregamento que falhou nunca é refeito.
- [x] 8. Simulado: enquanto a próxima questão carrega, a resposta vai para a questão errada; a pré-carga que falhou fica presa no cache.
- [x] 8b. (achado ao testar) Navegação rápida: a tela anterior terminava de carregar por cima da nova. Descartar
      respostas da API que chegam depois de outra navegação.
- [x] Testes desta parte: gabarito nunca sai antes da resposta; rotas de administração exigem o organizador;
      isolamento entre alunos; entrega do simulado; Host e Origin.

**Parte 2: robustez** ✅ (versão 0.5.4)
- [x] 9. Migração interrompida no meio deixa o `aluno.db` parcial e o aluno sem questões nem progresso (confirmar com teste).
- [x] 10. Sem limite de tamanho de pedido (rascunho de centenas de MB, `/api/turma/entrar`); cadastro ilimitado pela rede.
- [x] 11. `_resultado`/`_nota_tri` com `IN ()` vazio: a lista de simulados quebra se o banco novo não tiver aquele ano.
- [x] 12. Nome com acento em maiúsculas (`COLLATE NOCASE` só vale para ASCII): login falha e permite duplicata.
- [x] 13. `.sha256` vazio dá `IndexError` (500); `/api/versao?verificar=1` liberado pela rede gasta a cota do GitHub.
- [x] 14. `turma.abrir()` diz que abriu mesmo se o servidor não subiu.
- [x] 15. Testes: migração, SHA-256, lembrete uma vez por dia, rascunho (vazio apaga, grande recusa), remover
      participante, nota TRI só com escala conferida, `plano` nos limites.
- [x] Pré-requisitos antigos: `esc()` em gabarito/alternativa; `/api/proxima` sem a lista de vistas na URL; importador
      validando `A`–`E` e trocando URLs por regex; questões com 4 alternativas (a fonte não tem a E; aviso em todas as telas, ADR 0003).
- [x] (achado ao testar) Plano com a prova já passada mostrava "Semana da prova".
- [x] (achado no CI) Os testes da API criam um `data/` vazio: o workflow extrai o pacote de dados com `-Force`.
- [ ] 14 sem teste automático (simular porta tomada por outro programa é instável no Windows); conferido na leitura.

**Parte 3: desempenho (PC fraco com sala cheia, tablet)** ✅ (versão 0.5.5)
- [x] 16. Rascunho: desenhar só o trecho novo no `pointermove`; cor calculada uma vez; borracha redesenha uma vez por evento.
- [x] 17. Imagens: `Cache-Control: immutable` em `/imagens/` (nome = hash do conteúdo); `width`/`height` ou `aspect-ratio`;
      ~~BMP convertido para PNG~~: descartado; são 10 arquivos de 64 KB (0,7% das imagens), e converter mudaria nomes no banco e no pacote de dados.
- [x] 18. Simulado: resultado e nota TRI calculados uma vez (guardados na entrega); lista sem recalcular; revisão sem
      buscar o simulado a cada questão.
- [x] 19. `_revisoes` só com as questões que já tiveram erro; grade do simulado sem recriar os 90 botões; marcar sem
      redesenhar a questão; prática com menos idas e voltas (questão junto com `/api/proxima`); guia em cache;
      `/api/turma/eu` sem bloquear a navegação; GZip.
- [x] (achado ao testar) `getCoalescedEvents()` pode vir vazio: o rascunho perdia o movimento e desenhava só o ponto inicial.
- Mantido: `/api/estatisticas` e `/api/plano` repetem uma consulta por área; juntar acoplaria duas telas por um ganho pequeno.

**Parte 4: menores** ✅ (versão 0.5.6, ADR 0027)
- [x] Cookie da turma com validade e "Sair" que invalida a sessão no servidor.
- [x] Cadeia de build: actions fixadas por SHA, `contents: write` só no passo de anexar, hash do zip do Python e do
      `dados.zip`, `pip --require-hashes`; assinatura Ed25519 do `.sha256` avaliada e adiada (ADR 0027).
- [x] Código duplicado de certa/errada e da grade (`renderizarQuestao`, `resultadoSimulado`, `revisarQuestaoSimulado`).
- [x] `ip_local` com VPN/Hyper-V: mostrar todos os IPs privados.
- [x] `markdown.js`: só imagens locais (`/imagens/`), nada remoto (feito na Parte 1).

## Pré-requisitos do modo turma (revisão de código, 2026-11-08)
- ✅ **Uma conexão SQLite por requisição** (v0.4.4): dependência `banco()` em `app/main.py`, `INSERT ... RETURNING id`
  em `responder`. Conferido com 8 alunos simultâneos (200 respostas, todas com o id certo).
- ✅ Identificar o aluno antes de abrir em `0.0.0.0`: nome + PIN e cookie assinado (ADR 0022). `TrustedHostMiddleware`
  dispensado: o servidor da turma só existe enquanto ela está aberta, e o local só escuta em 127.0.0.1.
- `/api/proxima`: não mandar todas as questões vistas na URL (passa do limite em sessões muito longas).
- `esc()` nos campos vindos da fonte que entram no HTML (letra, gabarito) ou validar `A-E` no importador.
- Importador: trocar URLs de imagem pelo regex, não por substring.
- 7 questões vêm com só 4 alternativas da fonte (ids 539, 783, 1305, 2256, 2326, 2475, 2497).

## Melhorias registradas (backlog)
- Teste automatizado do simulado (montagem do dia, validação das respostas, resultado), com banco temporário.
- TRI: cobertura atual de 47 das 60 combinações ano/área (2009–2023). Sem nota: 2009 CN/CH, 2016 CN/CH/LC e 2017
  (a ordem do enem.dev não casa com nenhum caderno oficial); 2011 CN, 2013 MT, 2018 CN e 2019 MT (o ajuste não confere
  com a escala do INEP, causa a investigar: provavelmente a ordem das respostas no arquivo de participantes).
- TRI no treino livre: mostrar a dificuldade (parâmetro b) de cada questão e priorizar as fáceis erradas.
- Redação: gráfico da evolução da nota; dica da competência mais fraca; sincronizar `redacao.json` como o guia.
- Edital 2027: editar `app/conteudo/guia.md`, versao 2027.1, e dar push (passo a passo na ADR 0008).
- Navegação inferior fixa no celular (hoje o menu ocupa duas linhas em 390 px).
- Esconder a dica de atalhos de teclado em telas de toque.
- Descrições de texto para as imagens das questões (acessibilidade para cegos; ADR 0005).
- Importador: avisar no fim quantas imagens faltaram, com um resumo.
- Testes automatizados da API (pytest) antes do modo escola.
