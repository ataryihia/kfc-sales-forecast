const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export type Store = {
  id: number;
  name: string;
  external_code: string | null;
};

export type ForecastProduct = {
  id: number;
  name: string;
  sku: string;
};

export type ForecastItem = {
  hour: number;
  product: ForecastProduct;
  predicted_quantity: number;
};

export type Forecast = {
  store: {
    id: number;
    name: string;
  };
  date: string;
  generated_at: string;
  items: ForecastItem[];
};

export type GenerateForecastResponse = {
  target_date: string;
  status: string;
  items_created: number;
};

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export async function fetchStores(): Promise<Store[]> {
  return request<Store[]>("/api/stores");
}

export async function fetchForecast(storeId: number, date: string): Promise<Forecast> {
  return request<Forecast>(`/api/forecasts?store_id=${storeId}&date=${date}`);
}

export async function generateForecast(date: string): Promise<GenerateForecastResponse> {
  return request<GenerateForecastResponse>("/api/forecasts/generate", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ target_date: date }),
  });
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, init);
  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload.detail) {
        message = payload.detail;
      }
    } catch {
      // Keep the status-based fallback message.
    }
    throw new ApiError(message, response.status);
  }
  return response.json() as Promise<T>;
}
