export default function FileUploadButton({
  label,
  busyLabel,
  disabled = false,
  onChange,
  className = "",
}) {
  return (
    <label className={`file-upload-btn btn btn-ghost ${className}`.trim()}>
      {disabled ? busyLabel || label : label}
      <input type="file" hidden disabled={disabled} onChange={onChange} />
    </label>
  );
}
