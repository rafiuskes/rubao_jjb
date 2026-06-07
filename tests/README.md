# Testes E2E — processo lead → WhatsApp

Valida o "processo" da landing: o formulário de agendamento que monta a
mensagem e abre o WhatsApp. O foco é **resiliência a falha**, não só o caminho feliz.

## Rodar localmente

```bash
npm install
npx playwright install chromium   # baixa o browser (1ª vez)
npm test
```

O Playwright sobe sozinho um servidor estático (`python3 -m http.server 8080`)
e roda a suíte no Chromium.

## Cenários cobertos (`e2e.spec.js`)

| # | Cenário | Garante |
|---|---------|---------|
| A | Nome vazio | Bloqueia, mostra erro acessível (`aria-invalid`) e **não navega** |
| B | Telefone inválido | Bloqueia e orienta o formato com DDD |
| C | Sucesso | `wa.me` com número de destino, objetivo e telefone normalizado (DDI 55) |
| D | **Popup bloqueado** | Cai para navegação na mesma aba — o lead não se perde |
| E | Link de fallback | Existe sempre, mesmo sem preencher o formulário |

## Por que isso importa

A falha mais comum em "form → WhatsApp" é o **bloqueador de popup** engolir o
`window.open` em silêncio: o usuário clica, nada acontece, o lead some. O
cenário **D** trava justamente essa regressão.
