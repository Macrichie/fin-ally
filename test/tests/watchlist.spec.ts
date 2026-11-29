import { test, expect } from '@playwright/test';

test.describe('Watchlist Management', () => {
  test('should add a ticker to the watchlist via API', async ({ request }) => {
    const response = await request.post('/api/watchlist', {
      data: { ticker: 'PYPL' },
    });
    expect(response.ok()).toBeTruthy();

    // Verify it appears in the watchlist
    const listResponse = await request.get('/api/watchlist');
    const data = await listResponse.json();
    const items = Array.isArray(data) ? data : data.tickers;
    const tickers = items.map((entry: any) => entry.ticker);
    expect(tickers).toContain('PYPL');
  });

  test('should remove a ticker from the watchlist via API', async ({ request }) => {
    // First ensure the ticker exists
    await request.post('/api/watchlist', { data: { ticker: 'PYPL' } });

    const response = await request.delete('/api/watchlist/PYPL');
    expect(response.ok()).toBeTruthy();

    // Verify it no longer appears
    const listResponse = await request.get('/api/watchlist');
    const data = await listResponse.json();
    const items = Array.isArray(data) ? data : data.tickers;
    const tickers = items.map((entry: any) => entry.ticker);
    expect(tickers).not.toContain('PYPL');
  });

  test('should show added ticker in the UI', async ({ page, request }) => {
    // Add ticker via API
    await request.post('/api/watchlist', { data: { ticker: 'PYPL' } });

    await page.goto('/');
    await page.waitForTimeout(3000);

    // Verify PYPL appears in the watchlist on the page
    await expect(page.getByText('PYPL').first()).toBeVisible({ timeout: 10_000 });

    // Cleanup
    await request.delete('/api/watchlist/PYPL');
  });

  test('should not show removed ticker in the UI', async ({ page, request }) => {
    // Ensure ticker exists, then remove it
    await request.post('/api/watchlist', { data: { ticker: 'PYPL' } });
    await request.delete('/api/watchlist/PYPL');

    await page.goto('/');
    await page.waitForTimeout(3000);

    // PYPL should not be visible
    const pyplLocator = page.getByText('PYPL', { exact: true });
    await expect(pyplLocator).not.toBeVisible({ timeout: 5_000 });
  });

  test('should return 409 when adding duplicate ticker', async ({ request }) => {
    // AAPL is in the default watchlist
    const response = await request.post('/api/watchlist', {
      data: { ticker: 'AAPL' },
    });
    expect(response.status()).toBe(409);
  });
});
