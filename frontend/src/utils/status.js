export function statusClass(status) {
  if (!status || status === "Не сдано") return "pending";
  const lower = status.toLowerCase();

  // Негативные варианты должны подсвечиваться как предупреждение,
  // а не попадать в ветку "зачтено" по подстроке "зачт".
  if (lower.includes("не зачт")) return "warning";

  if (
    lower.includes("сдан") ||
    lower.includes("принят") ||
    lower.includes("выполн") ||
    lower.includes("зачт")
  ) {
    return "done";
  }
  if (lower.includes("провер") || lower.includes("ожид")) {
    return "review";
  }
  return "warning";
}
