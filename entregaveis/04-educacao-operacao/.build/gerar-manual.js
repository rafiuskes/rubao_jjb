const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, LevelFormat, HeadingLevel, BorderStyle, WidthType,
  ShadingType, PageNumber, Header, Footer, PageBreak, TableOfContents
} = require("docx");

// ---------- tokens ----------
const RED = "C20E0E", BLACK = "111111", GRAY = "4A4A4F", LIGHT = "F2F2F4", YELLOWBG = "FFF7D6";
const CW = 9026; // A4 content width (DXA) com margens de 1"
const border = { style: BorderStyle.SINGLE, size: 1, color: "D9D9DE" };
const borders = { top: border, bottom: border, left: border, right: border };
const cellMargins = { top: 80, bottom: 80, left: 120, right: 120 };

// ---------- helpers ----------
const T = (text, o = {}) => new TextRun({ text, ...o });
const P = (text, o = {}) => new Paragraph({ children: Array.isArray(text) ? text : [T(text, o.run || {})], spacing: { after: o.after ?? 120, before: o.before ?? 0 }, alignment: o.align, ...o.p });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [T(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [T(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [T(t)] });
const BUL = (t, run = {}) => new Paragraph({ numbering: { reference: "bul", level: 0 }, spacing: { after: 60 }, children: Array.isArray(t) ? t : [T(t, run)] });
const NUM = (t, ref = "num") => new Paragraph({ numbering: { reference: ref, level: 0 }, spacing: { after: 60 }, children: Array.isArray(t) ? t : [T(t)] });
const SPACER = (h = 80) => new Paragraph({ spacing: { after: h }, children: [T("")] });

function cell(content, { w, fill, bold, color, align } = {}) {
  const runs = Array.isArray(content) ? content : [T(String(content), { bold, color })];
  return new TableCell({
    borders, width: { size: w, type: WidthType.DXA }, margins: cellMargins,
    shading: fill ? { fill, type: ShadingType.CLEAR } : undefined,
    children: [new Paragraph({ alignment: align, children: runs })],
  });
}
function table(widths, rows) {
  return new Table({
    width: { size: CW, type: WidthType.DXA }, columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,
      children: r.map((c, j) => typeof c === "object" && c.runs
        ? cell(c.runs, { w: widths[j], fill: c.fill, align: c.align })
        : cell(c, { w: widths[j], fill: i === 0 ? BLACK : undefined, bold: i === 0, color: i === 0 ? "FFFFFF" : undefined })),
    })),
  });
}
// callout box (single-cell shaded table)
function callout(text, fill = YELLOWBG) {
  return new Table({
    width: { size: CW, type: WidthType.DXA }, columnWidths: [CW],
    rows: [new TableRow({ children: [new TableCell({
      borders: { top: { style: BorderStyle.SINGLE, size: 2, color: RED }, bottom: { style: BorderStyle.SINGLE, size: 2, color: RED }, left: { style: BorderStyle.SINGLE, size: 12, color: RED }, right: border },
      width: { size: CW, type: WidthType.DXA }, margins: { top: 120, bottom: 120, left: 160, right: 160 },
      shading: { fill, type: ShadingType.CLEAR },
      children: Array.isArray(text) ? text : [new Paragraph({ children: [T(text)] })],
    })] })],
  });
}

// =================================================================
const doc = new Document({
  creator: "Rubão Team",
  title: "Manual da Metodologia GROUNDWORK",
  styles: {
    default: { document: { run: { font: "Arial", size: 22, color: GRAY } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 30, bold: true, color: RED, font: "Arial" },
        paragraph: { spacing: { before: 320, after: 160 }, outlineLevel: 0, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: RED, space: 4 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 25, bold: true, color: BLACK, font: "Arial" },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 22, bold: true, color: RED, font: "Arial" },
        paragraph: { spacing: { before: 160, after: 80 }, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 260 } } } }] },
      { reference: "check", levels: [{ level: 0, format: LevelFormat.BULLET, text: "❑", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 260 } } } }] },
      { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 260 } } } }] },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [T("RUBÃO TEAM · Metodologia GROUNDWORK", { color: "9A9AA2", size: 16 })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [T("Documento interno · Página ", { color: "9A9AA2", size: 16 }), new TextRun({ children: [PageNumber.CURRENT], color: "9A9AA2", size: 16 })] })] }) },
    children: [
      // ---------- CAPA ----------
      new Paragraph({ spacing: { before: 2200, after: 0 }, alignment: AlignmentType.CENTER, children: [T("RUBÃO TEAM", { bold: true, size: 64, color: BLACK })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [T("JIU-JITSU · BRASÍLIA-DF", { size: 22, color: RED, bold: true })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 80 }, children: [T("Manual da Metodologia GROUNDWORK", { bold: true, size: 40, color: RED })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [T("Guia do Professor — padrão de ensino, avaliação e operação", { size: 24, color: GRAY })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 800 }, children: [T("“Você começa no G0. E só avança quando domina.”", { italics: true, size: 26, color: BLACK })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 1600 }, children: [T("Documento interno · versão 1.0 · uso exclusivo da equipe Rubão Team", { size: 18, color: "9A9AA2" })] }),
      new Paragraph({ children: [new PageBreak()] }),

      // ---------- SUMÁRIO ----------
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [T("Sumário")] }),
      new TableOfContents("Sumário", { hyperlink: true, headingStyleRange: "1-2" }),
      new Paragraph({ children: [new PageBreak()] }),

      // ========== 1. METODOLOGIA ==========
      H1("1. A Metodologia GROUNDWORK"),
      P("A Metodologia GROUNDWORK existe para resolver a maior causa de desistência no Jiu-Jitsu: o iniciante se sentir perdido e sobrecarregado. Em vez de jogar o aluno no caos, nós construímos a habilidade em camadas — uma sobre a outra. O aluno começa no G0 (a base) e só avança quando demonstra domínio da camada atual."),
      callout([ new Paragraph({ children: [T("Regra de ouro: ", { bold: true, color: BLACK }), T("ninguém pula etapa e ninguém fura fila. A progressão é por DOMÍNIO demonstrável, com critérios claros e iguais para todos os professores.")] }) ]),
      SPACER(),
      H2("Os 3 valores que sustentam o método"),
      NUM([T("Eficiência — ", { bold: true, color: BLACK }), T("técnica e alavanca acima da força bruta. É o porquê de existir o método.")]),
      NUM([T("Paciência — ", { bold: true, color: BLACK }), T("dominar antes de subir. É o porquê das camadas.")]),
      NUM([T("Controle — ", { bold: true, color: BLACK }), T("autodomínio dentro e fora do tatame. É o que o aluno leva para a vida.")]),
      P([T("Primeira regra cultural visível: ", { bold: true, color: BLACK }), T("“Deixe o ego na porta. Bater faz parte de aprender.”")], { before: 80 }),

      // ========== 2. CÓDIGO DE CONDUTA ==========
      H1("2. Código de Conduta"),
      P("Inspirado no padrão das principais federações (IBJJF). Vale para alunos, professores e responsáveis. É lido na primeira aula e fica visível no mural."),
      H3("No tatame"),
      BUL("Higiene: unhas curtas, kimono/uniforme limpo, pés limpos, sem acessórios."),
      BUL("Pontualidade e saudação ao entrar e sair do tatame."),
      BUL("Respeito a todos os parceiros e graduações — o tatame é de todos."),
      BUL("O tap (bater) é sagrado: bateu, o parceiro solta na hora. Quem aplica, controla."),
      BUL("Deixe o ego na porta: treino não é competição com o colega de equipe."),
      H3("Seção especial — Pais e responsáveis (turma Kids)"),
      P("As crianças aprendem mais pelo exemplo do que pela regra. Por isso, pedimos aos responsáveis:"),
      BUL("Dê o exemplo: respeite o professor e a metodologia, mesmo quando discordar — converse em particular."),
      BUL("Fair play: valorize o esforço e o comportamento, não só a vitória."),
      BUL("Não treine “da arquibancada”: evite corrigir ou instruir seu filho durante a aula."),
      BUL("Confie no processo das camadas: a evolução da criança tem o tempo dela."),

      // ========== 3. ESTRUTURA DE AULA ==========
      H1("3. Estrutura de Aula Padrão"),
      P("A aula tem blocos de tempo fixos — isso é selo de qualidade premium e garante consistência entre professores. Para iniciantes e visitantes (aula experimental), dê mais peso aos rounds POSICIONAIS: eles protegem o novato e geram progresso visível."),
      table([2400, 1100, 1100, 1100, 2326], [
        ["Bloco", "60 min", "75 min", "90 min", "Objetivo"],
        ["Abertura & ritual (saudação, valor do dia)", "5", "5", "5", "Foco e cultura"],
        ["Aquecimento específico (mobilidade + movimentos da camada)", "8", "10", "10", "Preparar o corpo"],
        ["Revisão da camada anterior", "5", "8", "10", "Consolidar a base"],
        ["Técnica do dia (foco da camada)", "12", "18", "20", "Aprendizado central"],
        ["Drills da técnica (repetição c/ resistência progressiva)", "10", "12", "15", "Transformar saber em domínio"],
        ["Rounds POSICIONAIS (restritos à posição estudada)", "15", "17", "20", "Aplicar sob pressão segura"],
        ["Rola aberta (por nível; opcional p/ G0)", "0", "0", "5", "Integração"],
        ["Volta à calma & fechamento (valor + saudação)", "5", "5", "5", "Recuperação + cultura"],
      ]),
      SPACER(),
      H3("Princípios didáticos (transversais)"),
      BUL("Uma aula = um conceito. Não sobrecarregue."),
      BUL("Demonstra → fraciona → repete → resiste (do simples ao complexo)."),
      BUL("Entrada contínua: qualquer aula é um ponto de entrada válido — nenhum aluno sente que “perdeu o começo”."),
      BUL("Linguagem positiva: corrija o movimento, nunca humilhe o aluno."),
      callout([ new Paragraph({ children: [T("Regra de segurança da turma: ", { bold: true, color: BLACK }), T("o aluno G0 NUNCA é obrigado a rolar livre. A intensidade é dada pela camada do aluno, não pela turma. Em turma mista, o professor define duplas e nível de resistência por camada.")] }) ], LIGHT),

      // ========== 4. SEGURANÇA ==========
      H1("4. Segurança em Primeiro Lugar"),
      P("Ensinar a cair com segurança e a bater (tap) é PRÉ-REQUISITO do G0 — vem antes de qualquer ataque. Isso remove o maior medo de iniciantes, defesa pessoal, crianças e idosos, e é também um argumento comercial forte."),
      callout([ new Paragraph({ children: [T("“As lesões mais catastróficas vêm do peso do corpo caindo de forma insegura, não das finalizações.” ", { italics: true }), T("— princípio amplamente defendido no BJJ (ex.: John Danaher).", { size: 18, color: GRAY })] }) ], LIGHT),
      SPACER(),
      H3("Itens de segurança ensinados no G0"),
      BUL("Ukemi (quedas/amortecimento) para frente, para trás e para o lado, protegendo a cabeça."),
      BUL("Technical stand-up (levantar com segurança) e postura defensiva em pé."),
      BUL("Etiqueta do tap: bater cedo e sem vergonha; soltar imediatamente quando o parceiro bate."),
      BUL("Comunicação: avisar lesões/limitações ao professor e ao parceiro antes do treino."),

      // ========== 5. MAPA DAS CAMADAS ==========
      H1("5. O Mapa das Camadas (GROUNDWORK)"),
      P("Cada camada tem o que se aprende e um critério objetivo e demonstrável ao vivo para avançar. Critérios padronizados protegem a retenção e são o argumento premium central do método."),
      table([1500, 3200, 4326], [
        ["Camada", "O que se domina", "Critério objetivo de avanço (exemplos)"],
        ["G0", "Base: fundamentos, segurança, vocabulário, movimentação", "Cai com segurança; usa o tap; faz shrimp e ponte; nomeia 4 posições (ver §6)"],
        ["G1", "Sobrevivência e fuga", "Escapa da montada e do cem-quilos com calma; sobrevive 1 min sem ser finalizado a partir de posição inferior"],
        ["G2", "Controle e passagens", "Passa a guarda e estabiliza; mantém a posição dominante sob resistência leve"],
        ["G3", "Finalização", "Encadeia controle → ataque; aplica 2 finalizações de alta porcentagem com controle"],
        ["G4+", "Jogo próprio", "Estratégia e encadeamentos; identidade técnica; constrói o próprio sistema"],
      ]),

      // ========== 6. AVALIAÇÃO G0 -> G1 ==========
      H1("6. Avaliação: passagem do G0 → G1"),
      P("A avaliação combina técnica, segurança e comportamento. É feita ao vivo e padronizada entre professores — dois alunos no mesmo nível devem receber o mesmo critério."),
      H3("A) Segurança (eliminatório — TODOS obrigatórios)"),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Sabe bater (tap) correta e imediatamente, e respeita o tap do colega.")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Executa quedas/ukemi protegendo a cabeça.")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Sabe levantar com segurança (technical stand-up).")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Conhece e respeita a etiqueta e a higiene do tatame.")] }),
      H3("B) Fundamentos técnicos (dominar todos)"),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Shrimp (fuga de quadril) para os dois lados, com fluidez.")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Ponte (bridge/upa) com transferência de peso correta.")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Postura na guarda fechada (não se deixa desestabilizar facilmente).")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Reconhece e nomeia 4 posições básicas (montada, cem-quilos/side, guarda, costas).")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Pegadas (grips) básicas na gola e na manga.")] }),
      H3("C) Movimentação e corpo"),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Transição básica entre posições sem “travar”.")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Noção de base e equilíbrio (não cai à toa quando empurrado).")] }),
      H3("D) Comportamento e cultura (qualitativo)"),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Assiduidade mínima consistente nas últimas semanas.")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Respeito, disciplina e companheirismo demonstrados.")] }),
      new Paragraph({ numbering: { reference: "check", level: 0 }, children: [T("Treina com segurança e controle com colegas de níveis diferentes.")] }),
      SPACER(),
      H3("Critério de decisão"),
      table([2600, 6426], [
        ["Resultado", "Condição"],
        [{ runs: [T("✅ Aprovado para G1", { bold: true, color: "1A7A1A" })] }, "100% do bloco A + ≥ 90% de B/C + aprovação qualitativa em D"],
        [{ runs: [T("🔁 Em consolidação", { bold: true, color: "B8860B" })] }, "Falha em itens de B/C → reforço dirigido, reavaliar em 2–3 semanas"],
        [{ runs: [T("⛔ Retido (segurança)", { bold: true, color: RED })] }, "Qualquer falha no bloco A → não avança até corrigir (inegociável)"],
      ]),
      SPACER(),
      callout([ new Paragraph({ children: [T("Ritual de passagem: ", { bold: true, color: BLACK }), T("ao subir de camada, o aluno recebe reconhecimento simbólico (registro no mural/app, menção na aula, selo). Isso transforma a metodologia em gamificação real e aumenta a retenção.")] }) ]),

      // ========== 7. JORNADA 90 DIAS ==========
      H1("7. Jornada de 90 Dias & Retenção"),
      P("70%+ dos faixas-brancas desistem antes da faixa-azul, a maioria nos primeiros 90 dias. Por isso, os primeiros 90 dias são o produto mais importante. Venda a aula experimental já anunciando “seu plano dos primeiros 90 dias”."),
      H3("Onboarding com toques humanos (1º mês)"),
      table([1600, 7426], [
        ["Quando", "Ação"],
        ["Dia 1", "Boas-vindas; apresentar a turma; explicar o G0 e a regra de ouro"],
        ["Primeiros dias", "Ligação/mensagem do PRÓPRIO professor (contato pessoal aumenta muito a permanência)"],
        ["Semana 1", "Recap + prévia do currículo da camada; definir 1 meta simples"],
        ["Semana 2", "Reconhecimento do instrutor em aula (1 elogio específico e público)"],
        ["Semanas 3–4", "Revisão de metas de 5 min; confirmar hábito (meta: frequência consistente)"],
      ]),
      SPACER(),
      H3("Alavancas comportamentais de retenção"),
      NUM([T("Monitorar faltas: ", { bold: true, color: BLACK }), T("aluno com 2 aulas seguidas perdidas é risco alto → check-in pessoal em até 48h.")]),
      NUM([T("Fabricar amizades cedo: ", { bold: true, color: BLACK }), T("designar training buddy no G0. Meta: 3 conexões no 1º mês — aluno com 3+ amizades raramente sai.")]),
      NUM([T("Progressão visível: ", { bold: true, color: BLACK }), T("tornar as camadas GROUNDWORK visíveis no mural/app — o aluno enxerga para onde está indo.")]),
      H3("Gamificação das camadas"),
      P("Cada camada dominada vira um selo/registro visível. Adicione patches de assiduidade e “aluno destaque” para preencher o vácuo emocional entre as graduações oficiais de faixa — exatamente onde o iniciante desanima. Crie pontes entre trilhas (convidar o aluno de performance para o time de competição; plano família)."),

      // ========== 8. OPERAÇÃO ==========
      H1("8. Operação: padronização entre professores"),
      P("O maior risco de retenção é a promoção que “parece aleatória”. Para evitar:"),
      BUL("Use sempre os mesmos critérios objetivos por camada (§5 e §6)."),
      BUL("Registre a avaliação de cada aluno (planilha de acompanhamento por nível)."),
      BUL("Conjunto enxuto e fechado de técnicas por camada — qualidade sobre quantidade."),
      BUL("Calibre o vocabulário por público (não use “guerreiro/dominação” com idosos, pais e iniciantes)."),
      BUL("Guardrail de integridade: nunca prometa que “o Jiu-Jitsu garante” algo; diga “praticantes avançados apresentam”. Nunca posicione a aula como terapia."),

      // ========== ANEXO ==========
      H1("Anexo — Fontes de referência"),
      P("Princípios deste manual fundamentados em fontes verificadas:"),
      BUL("Gracie Combatives / Gracie Decatur — segurança como prioridade nº1; conjunto enxuto de técnicas."),
      BUL("Roy Dean Academy — progressão por domínio demonstrável de técnicas catalogadas."),
      BUL("IBJJF — código de conduta para coaches e pais."),
      BUL("Gymdesk, KombatEvolve, BlackBeltCRM — estrutura de aula, onboarding e retenção de 90 dias."),
      BUL("Estudos (PMC 2024; Mickelsson 2019) — usar linguagem calibrada: “praticantes apresentam”, nunca “garante”."),
      P([T("Lista completa de URLs no documento ", { size: 18, color: GRAY }), T("00-plano-mestre/plano-mestre.md.", { size: 18, color: GRAY, italics: true })]),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync("../Manual_Metodologia_GROUNDWORK.docx", buf);
  console.log("OK: Manual_Metodologia_GROUNDWORK.docx gerado (" + buf.length + " bytes)");
});
