export function asList(data) {
  if (Array.isArray(data)) return data;

  for (const key of [
    "memories", "results", "sources", "conflicts",
    "logs", "items", "entities", "decisions",
    "quarantined", "records"
  ]) {
    if (Array.isArray(data?.[key])) return data[key];
  }

  return [];
}
