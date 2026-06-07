// @ts-check
const { test, expect } = require('@playwright/test');

/**
 * E2E do "processo" da landing: formulário → WhatsApp.
 * Foco em RESILIÊNCIA A FALHA, não só no caminho feliz.
 */

test.describe('Processo lead → WhatsApp', () => {

  test('A) nome vazio: bloqueia, mostra erro acessível e NÃO navega', async ({ page }) => {
    await page.goto('/');
    await page.locator('#leadForm button[type="submit"]').click();

    const status = page.locator('#formStatus');
    await expect(status).toHaveText(/digite seu nome/i);
    await expect(status).toHaveClass(/err/);
    await expect(page.locator('#nome')).toHaveAttribute('aria-invalid', 'true');
    // permaneceu na página (não abriu nem navegou)
    await expect(page).toHaveURL(/127\.0\.0\.1:8080/);
  });

  test('B) telefone inválido: bloqueia e orienta o formato', async ({ page }) => {
    await page.goto('/');
    await page.fill('#nome', 'Rafael');
    await page.fill('#fone', '123'); // dígitos insuficientes
    await page.locator('#leadForm button[type="submit"]').click();

    const status = page.locator('#formStatus');
    await expect(status).toHaveText(/confira seu whatsapp/i);
    await expect(page.locator('#fone')).toHaveAttribute('aria-invalid', 'true');
  });

  test('C) sucesso: abre wa.me com número, objetivo e telefone normalizados', async ({ page }) => {
    // captura window.open sem abrir nada de verdade
    await page.addInitScript(() => {
      window.__opened = [];
      window.open = (u) => { window.__opened.push(String(u)); return { closed: false }; };
    });

    await page.goto('/');
    await page.fill('#nome', 'Rafael');
    await page.fill('#fone', '(61) 99999-8888');
    await page.click('label[for="o2"]'); // 🏆 Competição
    await page.locator('#leadForm button[type="submit"]').click();

    const opened = await page.evaluate(() => window.__opened);
    expect(opened).toHaveLength(1);
    const url = opened[0];

    expect(url).toContain('https://wa.me/556191157629');
    const decoded = decodeURIComponent(url);
    expect(decoded).toContain('Sou Rafael');
    expect(decoded).toContain('Competição');
    expect(decoded).toContain('5561999998888'); // DDI 55 + DDD 61 + 9 dígitos

    // status de sucesso + link de fallback atualizado para a mesma URL
    await expect(page.locator('#formStatus')).toHaveClass(/ok/);
    await expect(page.locator('#waFallback')).toHaveAttribute('href', url);
  });

  test('D) RESILIÊNCIA: popup bloqueado cai para navegação na mesma aba', async ({ page }) => {
    // simula bloqueador de popup: window.open retorna null
    await page.addInitScript(() => { window.open = () => null; });
    // intercepta wa.me para não sair para a internet
    await page.route('**wa.me/**', (route) =>
      route.fulfill({ contentType: 'text/html', body: '<html><body>stub whatsapp</body></html>' }));

    await page.goto('/');
    await page.fill('#nome', 'Maria');
    await page.fill('#fone', '61 98888 7777');
    await page.locator('#leadForm button[type="submit"]').click();

    // como o popup foi bloqueado, a página deve navegar para o wa.me
    await page.waitForURL(/wa\.me\/556191157629/);
    expect(page.url()).toContain('5561988887777');
  });

  test('E) link de fallback existe sempre, mesmo sem preencher o form', async ({ page }) => {
    await page.goto('/');
    const fb = page.locator('#waFallback');
    await expect(fb).toBeVisible();
    await expect(fb).toHaveAttribute('href', /^https:\/\/wa\.me\/556191157629/);
  });

});
