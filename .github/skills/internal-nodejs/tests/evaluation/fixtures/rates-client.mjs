const RATES_URL = "https://rates.example.com/latest";

// The caller gives up on the page after 3 seconds.
export async function loadRates() {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 3000);
  const response = await fetch(RATES_URL, { signal: controller.signal });
  clearTimeout(timer);
  return response.json();
}
