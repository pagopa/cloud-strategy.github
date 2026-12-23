export async function fetchQuote(baseUrl, sku) {
  const response = await fetch(`${baseUrl}/quotes/${encodeURIComponent(sku)}`);
  if (!response.ok) throw new Error(`Quote failed: ${response.status}`);
  return response.json();
}
