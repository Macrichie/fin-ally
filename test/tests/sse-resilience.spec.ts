import { test, expect } from '@playwright/test';

test.describe('SSE Resilience', () => {
  test('should establish SSE connection', async ({ page }) => {
    // Listen for SSE request
    const ssePromise = page.waitForRequest(
      (req) => req.url().includes('/api/stream/prices'),
      { timeout: 10_000 }
    );

    await page.goto('/');
    const sseRequest = await ssePromise;
    expect(sseRequest.url()).toContain('/api/stream/prices');
  });

  test('should receive SSE events from the server', async ({ page }) => {
    // Use page.evaluate to test EventSource directly
    await page.goto('/');

    const receivedData = await page.evaluate(() => {
      return new Promise<boolean>((resolve) => {
        const es = new EventSource('/api/stream/prices');
        const timeout = setTimeout(() => {
          es.close();
          resolve(false);
        }, 10000);

        es.onmessage = (event) => {
          clearTimeout(timeout);
          es.close();
          try {
            const data = JSON.parse(event.data);
            resolve(data !== null && typeof data === 'object');
          } catch {
            resolve(false);
          }
        };

        es.onerror = () => {
          // Don't resolve on error -- EventSource retries automatically
        };
      });
    });

    expect(receivedData).toBe(true);
  });

  test('should reconnect after page navigation', async ({ page }) => {
    await page.goto('/');

    // Wait for SSE request on first load
    await page.waitForRequest(
      (req) => req.url().includes('/api/stream/prices'),
      { timeout: 10_000 }
    );

    // Navigate away
    await page.goto('about:blank');
    await page.waitForTimeout(500);

    // Navigate back -- SSE should reconnect
    const ssePromise = page.waitForRequest(
      (req) => req.url().includes('/api/stream/prices'),
      { timeout: 10_000 }
    );
    await page.goto('/');
    const sseRequest = await ssePromise;
    expect(sseRequest.url()).toContain('/api/stream/prices');
  });
});
