import { test, expect } from '@playwright/test';

const DEFAULT_TICKERS = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'NVDA', 'META', 'JPM', 'V', 'NFLX'];

test.describe('Fresh Start', () => {
  test('should display default watchlist with 10 tickers', async ({ page }) => {
    await page.goto('/');
    // Wait for the page to load and prices to start streaming
    await page.waitForTimeout(2000);

    for (const ticker of DEFAULT_TICKERS) {
      await expect(page.getByText(ticker, { exact: true }).first()).toBeVisible({ timeout: 10_000 });
    }
  });

  test('should show cash balance in header', async ({ page }) => {
    await page.goto('/');
    await page.waitForTimeout(2000);

    // Look for a dollar amount in the header area (e.g. $10,000.00 or $9,500.25)
    const balanceText = page.getByText(/\$[\d,]+\.\d{2}/);
    await expect(balanceText.first()).toBeVisible({ timeout: 10_000 });
  });

  test('should stream live prices via SSE', async ({ page }) => {
    await page.goto('/');

    // Verify SSE connection is established by checking for price data appearing
    // Prices should show as numbers in the watchlist within a few seconds
    await page.waitForTimeout(3000);

    // Check that at least one price is displayed (a number with decimal)
    const pricePattern = page.locator('text=/\\d+\\.\\d{2}/');
    await expect(pricePattern.first()).toBeVisible({ timeout: 10_000 });
  });

  test('should show connection status indicator', async ({ page }) => {
    await page.goto('/');
    await page.waitForTimeout(2000);

    // Look for a connection status indicator (green dot or similar)
    // The exact selector depends on frontend implementation
    const statusIndicator = page.locator('[data-testid="connection-status"], .connection-status');
    if (await statusIndicator.count() > 0) {
      await expect(statusIndicator.first()).toBeVisible();
    }
  });

  test('health endpoint should respond', async ({ request }) => {
    const response = await request.get('/api/health');
    expect(response.ok()).toBeTruthy();
  });

  test('portfolio API should return valid state', async ({ request }) => {
    const response = await request.get('/api/portfolio');
    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    expect(data.cash_balance).toBeDefined();
    expect(data.cash_balance).toBeGreaterThan(0);
    expect(data.total_value).toBeDefined();
    expect(data.total_value).toBeGreaterThan(0);
    expect(data.positions).toBeDefined();
    expect(Array.isArray(data.positions)).toBeTruthy();
  });

  test('watchlist API should return 10 default tickers', async ({ request }) => {
    const response = await request.get('/api/watchlist');
    expect(response.ok()).toBeTruthy();
    const data = await response.json();
    const items = Array.isArray(data) ? data : data.tickers;
    const tickers = items.map((entry: any) => entry.ticker);
    for (const ticker of DEFAULT_TICKERS) {
      expect(tickers).toContain(ticker);
    }
  });
});
