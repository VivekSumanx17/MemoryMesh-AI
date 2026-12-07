import { useState, useCallback } from "react";

export function useRequest() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);

  const run = useCallback(async (request) => {
    setLoading(true);
    setError("");

    try {
      const response = await request();
      setData(response.data);
      return response.data;
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : detail
          ? JSON.stringify(detail)
          : err.message
      );

      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  return { loading, error, data, run };
}
