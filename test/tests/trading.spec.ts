import { test, expect } from '@playwright/test';

test.describe('Trading', () => {
  test('should buy shares and update portfolio', async ({ request }) => {
    // Get current state before trade
    const beforePortfolio = await request.get('/api/portfolio');
    const beforeData = await beforePortfolio.json();
    const cashBefore = beforeData.cash_balance;

    // Execute a buy trade using a ticker unlikely to have prior positions
    const tradeResponse = await request.post('/api/portfolio/trade', {
      data: { ticker: 'V', quantity: 2, side: 'buy' },
    });
    expect(tradeResponse.ok()).toBeTruthy();

    const tradeData = await tradeResponse.json();
    expect(tradeData.trade.ticker).toBe('V');
    expect(tradeData.trade.side).toBe('buy');
    expect(tradeData.trade.quantity).toBe(2);
    expect(tradeData.trade.price).toBeGreaterThan(0);

    // Cash should have decreased
    expect(tradeData.cash_balance).toBeLessThan(cashBefore);

    // Position should exist
    expect(tradeData.position.ticker).toBe('V');
    expect(tradeData.position.quantity).toBeGreaterThanOrEqual(2);
  });

  test('should sell shares and update portfolio', async ({ request }) => {
    // First buy some shares to ensure we have a position
    const buyResp = await request.post('/api/portfolio/trade', {
      data: { ticker: 'MSFT', quantity: 3, side: 'buy' },
    });
    expect(buyResp.ok()).toBeTruthy();
    const buyData = await buyResp.json();
    const cashAfterBuy = buyData.cash_balance;
    const posQty = buyData.position.quantity;

    // Then sell exactly the number we just bought (or all if we had more)
    const sellResponse = await request.post('/api/portfolio/trade', {
      data: { ticker: 'MSFT', quantity: posQty, side: 'sell' },
    });
    expect(sellResponse.ok()).toBeTruthy();

    const sellData = await sellResponse.json();
    expect(sellData.trade.side).toBe('sell');
    expect(sellData.trade.quantity).toBe(posQty);

    // Cash should have increased from the buy state
    expect(sellData.cash_balance).toBeGreaterThan(cashAfterBuy);

    // Position should be gone (fully sold = row deleted)
    expect(sellData.position).toBeNull();
  });

  test('should reject buy with insufficient cash', async ({ request }) => {
    // Try to buy way too many shares
    const response = await request.post('/api/portfolio/trade', {
      data: { ticker: 'AAPL', quantity: 100000, side: 'buy' },
    });
    expect(response.status()).toBe(400);
    const data = await response.json();
    expect(data.error).toBeTruthy();
  });

  test('should reject sell with insufficient shares', async ({ request }) => {
    const response = await request.post('/api/portfolio/trade', {
      data: { ticker: 'GOOGL', quantity: 999, side: 'sell' },
    });
    expect(response.status()).toBe(400);
    const data = await response.json();
    expect(data.error).toBeTruthy();
  });

  test('should reject negative quantity', async ({ request }) => {
    const response = await request.post('/api/portfolio/trade', {
      data: { ticker: 'AAPL', quantity: -5, side: 'buy' },
    });
    expect(response.status()).toBe(400);
  });

  test('should record trade in history', async ({ request }) => {
    await request.post('/api/portfolio/trade', {
      data: { ticker: 'NVDA', quantity: 2, side: 'buy' },
    });

    const historyResponse = await request.get('/api/portfolio/trades?limit=10');
    expect(historyResponse.ok()).toBeTruthy();
    const trades = await historyResponse.json();
    const nvdaTrade = trades.find((t: any) => t.ticker === 'NVDA');
    expect(nvdaTrade).toBeTruthy();
  });

  test('should show trade results via API', async ({ request }) => {
    // Execute a trade via API
    await request.post('/api/portfolio/trade', {
      data: { ticker: 'TSLA', quantity: 1, side: 'buy' },
    });

    // Verify via portfolio API
    const portfolio = await request.get('/api/portfolio');
    const data = await portfolio.json();
    const tslaPos = data.positions?.find((p: any) => p.ticker === 'TSLA');
    expect(tslaPos).toBeTruthy();
  });
});
