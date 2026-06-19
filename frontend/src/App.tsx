import { useEffect, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { ApiError, fetchForecast, fetchStores, generateForecast } from "./api/client";

function getTomorrowDateValue(): string {
  const date = new Date();
  date.setDate(date.getDate() + 1);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function formatHour(hour: number): string {
  return `${hour.toString().padStart(2, "0")}:00`;
}

export default function App() {
  const queryClient = useQueryClient();
  const [selectedStoreId, setSelectedStoreId] = useState<number | "">("");
  const [selectedDate, setSelectedDate] = useState(getTomorrowDateValue);

  const storesQuery = useQuery({
    queryKey: ["stores"],
    queryFn: fetchStores,
  });

  useEffect(() => {
    if (selectedStoreId === "" && storesQuery.data && storesQuery.data.length > 0) {
      setSelectedStoreId(storesQuery.data[0].id);
    }
  }, [selectedStoreId, storesQuery.data]);

  const forecastQuery = useQuery({
    queryKey: ["forecast", selectedStoreId, selectedDate],
    queryFn: () => fetchForecast(Number(selectedStoreId), selectedDate),
    enabled: selectedStoreId !== "" && selectedDate.length > 0,
    retry: false,
  });

  const generateMutation = useMutation({
    mutationFn: () => generateForecast(selectedDate),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["forecast", selectedStoreId, selectedDate] });
    },
  });

  const forecastItems = useMemo(() => forecastQuery.data?.items ?? [], [forecastQuery.data]);
  const forecastMissing = forecastQuery.error instanceof ApiError && forecastQuery.error.status === 404;

  return (
    <main className="page-shell">
      <section className="header-panel">
        <div>
          <p className="eyebrow">Operations dashboard</p>
          <h1>KFC Sales Forecast</h1>
        </div>
        <button
          className="primary-button"
          type="button"
          onClick={() => generateMutation.mutate()}
          disabled={selectedStoreId === "" || !selectedDate || generateMutation.isPending}
        >
          {generateMutation.isPending ? "Generating..." : "Generate Forecast"}
        </button>
      </section>

      <section className="controls" aria-label="Forecast filters">
        <label>
          Store
          <select
            value={selectedStoreId}
            onChange={(event) => setSelectedStoreId(Number(event.target.value))}
            disabled={storesQuery.isLoading || storesQuery.isError}
          >
            {storesQuery.data?.map((store) => (
              <option key={store.id} value={store.id}>
                {store.name}
              </option>
            ))}
          </select>
        </label>

        <label>
          Date
          <input type="date" value={selectedDate} onChange={(event) => setSelectedDate(event.target.value)} />
        </label>
      </section>

      {storesQuery.isLoading && <StatusMessage title="Loading stores" message="Fetching available restaurants." />}
      {storesQuery.isError && <StatusMessage title="Store load failed" message="Unable to load stores from the API." />}
      {generateMutation.isError && (
        <StatusMessage title="Generation failed" message={(generateMutation.error as Error).message} />
      )}

      {!storesQuery.isLoading && !storesQuery.isError && selectedStoreId !== "" && (
        <section className="table-section">
          <div className="table-header">
            <div>
              <h2>{forecastQuery.data?.store.name ?? "Forecast"}</h2>
              <p>{selectedDate}</p>
            </div>
            {forecastQuery.data?.generated_at && (
              <span>Generated {new Date(forecastQuery.data.generated_at).toLocaleString()}</span>
            )}
          </div>

          {forecastQuery.isLoading && <StatusMessage title="Loading forecast" message="Fetching forecast rows." />}
          {forecastMissing && (
            <StatusMessage title="No forecast yet" message="Generate a forecast for this store and date." />
          )}
          {forecastQuery.isError && !forecastMissing && (
            <StatusMessage title="Forecast load failed" message={(forecastQuery.error as Error).message} />
          )}
          {forecastQuery.isSuccess && forecastItems.length === 0 && (
            <StatusMessage title="No rows" message="No forecast items were returned for this selection." />
          )}
          {forecastItems.length > 0 && (
            <table>
              <thead>
                <tr>
                  <th>Hour</th>
                  <th>Product</th>
                  <th>Predicted Quantity</th>
                </tr>
              </thead>
              <tbody>
                {forecastItems.map((item) => (
                  <tr key={`${item.hour}-${item.product.id}`}>
                    <td>{formatHour(item.hour)}</td>
                    <td>
                      <strong>{item.product.name}</strong>
                      <span>{item.product.sku}</span>
                    </td>
                    <td>{item.predicted_quantity}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      )}
    </main>
  );
}

function StatusMessage({ title, message }: { title: string; message: string }) {
  return (
    <div className="status-message" role="status">
      <strong>{title}</strong>
      <span>{message}</span>
    </div>
  );
}
