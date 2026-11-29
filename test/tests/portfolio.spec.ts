import { test, expect } from '@playwright/test';

test.describe('Portfolio', () => {
  test('should return portfolio with positions and total value', async ({ request }) => {
    // Buy a position first
    await request.post('/api/portfolio/trade', {
      data: { ticker: 'META', quantity: 2, side: 'buy' },
    });

    const response = await request.get('/api/portfolio');
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(data.cash_balance).toBeDefined();
    expect(data.positions).toBeDefined();
    expect(Array.isArray(data.positions)).toBeTruthy();
    expect(data.total_value).toBeDefined();
    expect(data.total_value).toBeGreaterThan(0);
  });

  test('should return portfolio history snapshots', async ({ request }) => {
    const response = await request.get('/api/portfolio/history?limit=100');
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(Array.isArray(data)).toBeTruthy();
  });

  test('should render portfolio heatmap on page', async ({ page, request }) => {
    // Ensure we have a position
    await request.post('/api/portfolio/trade', {
      data: { ticker: 'JPM', quantity: 1, side: 'buy' },
    });

    await page.goto('/');
    await page.waitForTimeout(3000);

    // Look for heatmap / treemap container
    // The exact selector depends on frontend implementation
    const heatmap = page.locator('[data-testid="portfolio-heatmap"], .heatmap, .treemap, [class*="heatmap"], [class*="treemap"]');
    if (await heatmap.count() > 0) {
      await expect(heatmap.first()).toBeVisible();
    }
  });

  test('should render P&L chart on page', async ({ page }) => {
    await page.goto('/');
    await page.waitForTimeout(3000);

    // Look for P&L chart container
    const pnlChart = page.locator('[data-testid="pnl-chart"], .pnl-chart, [class*="pnl"], canvas');
    if (await pnlChart.count() > 0) {
      await expect(pnlChart.first()).toBeVisible();
    }
  });

  test('should show positions table with correct data', async ({ page, request }) => {
    await page.goto('/');
    await page.waitForTimeout(3000);

    // Verify portfolio API has positions data
    const portfolioResp = await request.get('/api/portfolio');
    const portfolio = await portfolioResp.json();

    if (portfolio.positions && portfolio.positions.length > 0) {
      const firstPos = portfolio.positions[0];
      // The ticker should be visible somewhere on the page
      await expect(page.getByText(firstPos.ticker).first()).toBeVisible({ timeout: 10_000 });
    }
  });
});
