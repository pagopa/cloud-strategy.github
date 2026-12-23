export const STOCK_TIMEOUT_MS = 2000;

export function createStockAdapter(baseUrl) {
  return {
    async levelOf(sku) {
      const response = await fetch(`${baseUrl}/stock/${encodeURIComponent(sku)}`, {
        signal: AbortSignal.timeout(STOCK_TIMEOUT_MS),
      });
      if (!response.ok) throw new Error(`Stock failed: ${response.status}`);
      return (await response.json()).level;
    },
  };
}
