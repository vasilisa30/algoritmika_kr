export default function SaveButton({
  state = "idle",
  disabled = false,
  onClick,
  labels = {},
  className = "",
}) {
  const {
    idle = "Сохранить",
    saving = "Сохранение...",
    saved = "Сохранено ✓",
  } = labels;

  let text = idle;
  let variant = "btn-primary";

  if (state === "saving") {
    text = saving;
  } else if (state === "saved") {
    text = saved;
    variant = "btn-success";
  }

  return (
    <button
      type="button"
      className={`btn ${variant} ${className}`.trim()}
      disabled={disabled || state === "saving"}
      onClick={onClick}
      aria-live="polite"
    >
      {text}
    </button>
  );
}
