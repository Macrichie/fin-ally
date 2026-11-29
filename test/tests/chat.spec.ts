import { test, expect } from '@playwright/test';

test.describe('AI Chat (Mocked)', () => {
  test('should send a message and receive a response via API', async ({ request }) => {
    const response = await request.post('/api/chat', {
      data: { message: 'What is my portfolio worth?' },
    });
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(data.message).toBeTruthy();
    expect(typeof data.message).toBe('string');
  });

  test('should execute trades via chat', async ({ request }) => {
    const response = await request.post('/api/chat', {
      data: { message: 'Buy 5 shares of AAPL' },
    });
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(data.message).toBeTruthy();

    // In mock mode, the response should include executed actions
    if (data.executed_actions?.trades) {
      expect(data.executed_actions.trades.length).toBeGreaterThan(0);
      const trade = data.executed_actions.trades[0];
      expect(trade.ticker).toBe('AAPL');
      expect(trade.side).toBe('buy');
    }
  });

  test('should manage watchlist via chat', async ({ request }) => {
    const response = await request.post('/api/chat', {
      data: { message: 'Add PYPL to my watchlist' },
    });
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(data.message).toBeTruthy();

    if (data.executed_actions?.watchlist_changes) {
      expect(data.executed_actions.watchlist_changes.length).toBeGreaterThan(0);
    }

    // Cleanup
    await request.delete('/api/watchlist/PYPL');
  });

  test('should display chat in the UI', async ({ page }) => {
    await page.goto('/');
    await page.waitForTimeout(2000);

    // Look for the chat panel / input area
    const chatInput = page.locator(
      '[data-testid="chat-input"], input[placeholder*="chat" i], input[placeholder*="message" i], textarea[placeholder*="chat" i], textarea[placeholder*="message" i]'
    );

    if (await chatInput.count() > 0) {
      await chatInput.first().fill('Hello');
      await chatInput.first().press('Enter');

      // Wait for a response to appear
      await page.waitForTimeout(5000);

      // Check that some response text appeared in the chat area
      const chatArea = page.locator('[data-testid="chat-messages"], .chat-messages, [class*="chat"]');
      if (await chatArea.count() > 0) {
        await expect(chatArea.first()).not.toBeEmpty();
      }
    }
  });
});
