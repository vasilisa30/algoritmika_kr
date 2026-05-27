export default function FormNotice({ message, type = "success" }) {
  if (!message) return null;

  return (
    <p
      className={`form-notice form-notice--${type}`}
      role={type === "error" ? "alert" : "status"}
      aria-live="polite"
    >
      {message}
    </p>
  );
}
