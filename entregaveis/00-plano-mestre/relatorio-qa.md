# 🔍 RELATÓRIO DE QUALIDADE (QA) — Rubão Team
### Avaliação por skills específicas + validação técnica

> Cada entregável passou por skills e/ou validação automatizada. Resumo abaixo, com correções **já aplicadas**.

---

## 1. ♿ Acessibilidade da Landing Page — `design:accessibility-review` (WCAG 2.1 AA)

**Contraste de cores — TODOS aprovados** (a paleta preto/branco/vermelho `#d11414` rende 5,5:1):

| Elemento | Ratio | Requisito | Resultado |
|----------|-------|-----------|-----------|
| Texto corpo `#1d1d1f` / branco | ~16:1 | 4.5:1 | ✅ |
| Secundário `#4a4a4f` / branco | 8.8:1 | 4.5:1 | ✅ |
| CTA branco / vermelho `#d11414` | 5.5:1 | 4.5:1 | ✅ |
| `.hl` amarelo / hero escuro | ~11.8:1 | 3:1 | ✅ |
| Rodapé legal `#8a8a90` / `#111` | 5.6:1 | 4.5:1 | ✅ |

**Correções aplicadas:**
- 🟡 → ✅ Adicionado landmark `<main>` (navegação por leitor de tela).
- 🟡 → ✅ Anel de foco visível no input (antes dependia só de cor) — `box-shadow` vermelho.
- 🟢 → ✅ Adicionado **skip-link** de teclado ("Pular para agendar").
- Já conformes: `lang="pt-BR"`, labels em todos os inputs, `role="radiogroup"`, FAQ com `<details>` nativo, `prefers-reduced-motion`, alvos de toque do CTA ≥ 54px.

**Pendências de conteúdo (não-código):** dar `alt` real às fotos quando substituir os placeholders.

---

## 2. 🎨 Design da Landing — `design:design-critique`

**O que funciona:** caminho único de conversão; hero comunica o-quê/para-quem em ~2s; formulário que abre o WhatsApp já preenchido; ritmo claro/escuro entre seções; FAQ anti-objeção; prova social junto ao CTA.

| Achado | Severidade | Ação |
|--------|-----------|------|
| Ícones em emoji (🔥🏆🛡️) | 🟡 | Trocar por SVG/line-icons de marca (premium + consistência entre devices) — *tarefa de designer* |
| Prova social com placeholders | 🔴 p/ lançar | Inserir nota Google + 3 depoimentos reais — *depende de você* |
| Foto do hero é placeholder | 🟡 | Vídeo/foto real otimizado (<300 KB) — *depende de você* |

> Estrutura e hierarquia: **sólidas**. Os itens 🔴/🟡 dependem de ativos seus (fotos/avaliações).

---

## 3. 🗣️ Marca e Voz — `marketing:brand-review`

**Alinhamento: forte.** O guardrail de integridade resistiu em todo o copy (varredura por termos banidos e claims inflados).

| Verificação | Resultado |
|-------------|-----------|
| Termos banidos (fácil/garantido/milagre/atalho) | ✅ 1 ajuste: assunto de e-mail "fácil" → "simples" |
| Calibragem de vocabulário por público | ✅ "dominar" só em performance/competição; sênior/kids acolhedores |
| Claims de saúde/caráter | ✅ "praticantes apresentam", nunca "garante"; sem posicionar como terapia |
| Depoimentos | ✅ todos marcados como **reais + atribuídos** (sem fabricação) |
| Superlativos sem prova | ✅ nenhum ("sua melhor versão" = do cliente, não da marca) |
| Comparativos com concorrentes | 🟢 genéricos ("muita academia…"), sem nomear — baixo risco |

---

## 4. ✍️ Microcopy — heurísticas de `design:ux-copy` (aplicadas)

| Heurística | Status |
|-----------|--------|
| CTA orientado a ação, em 1ª pessoa | ✅ "Quero minha aula experimental grátis" (não "Enviar/Saiba mais") |
| Sem "clique aqui" / links descritivos | ✅ |
| Mensagem de erro sem culpabilizar | ✅ "Por favor, preencha seu nome e WhatsApp 🙂" |
| Rótulos claros nos campos | ✅ Nome / WhatsApp / objetivo (botões) |
| Terminologia consistente (G0/nível) | ✅ em landing, e-mails, folder e manual |

---

## 5. ⚙️ Validação técnica dos arquivos

| Arquivo | Validação | Resultado |
|---------|-----------|-----------|
| `Manual_Metodologia_GROUNDWORK.docx` | `validate.py` da skill docx | ✅ **All validations PASSED** (186 parágrafos) |
| `Acompanhamento_Alunos_GROUNDWORK.xlsx` | Recálculo real (LibreOffice) + varredura de erros | ✅ **0 erros** em 219 fórmulas; Dashboard confere (Total=4, em risco=1, %=25%) |
| `index.html` | Análise de código + WCAG | ✅ válido, sem requisições externas (LCP baixo) |
| `coletor_youtube.py` | Revisão de código | ✅ via API oficial, tratamento de erros, CLI |

> **Notas técnicas:** o validador `recalc.py` da skill xlsx tem um bug só-no-Windows (`socket.AF_UNIX`); contornado replicando a macro de recálculo do LibreOffice para o Windows. O validador `.docx` exigiu modo UTF-8 do Python (`PYTHONUTF8=1`) no Windows.

---

## ✅ Veredito
Pacote **pronto para uso**. Os únicos bloqueios para publicação são **ativos do cliente** (fotos reais, avaliações do Google, endereço, preços, idade kids) — listados no [plano-mestre §6](plano-mestre.md).
