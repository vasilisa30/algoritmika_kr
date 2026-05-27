export default function ProgressBar({ value }) {
  const percent = Math.round(Math.min(100, Math.max(0, Number(value) || 0)));
  return (
    <section className="progress-wrap">
      <header className="progress-label">
        <span>{"\u041f\u0440\u043e\u0433\u0440\u0435\u0441\u0441"}</span>
        <span>{percent}%</span>
      </header>
      <p className="progress-bar" role="progressbar" aria-valuenow={percent}>
        <span style={{ width: `${percent}%` }} />
      </p>
    </section>
  );
}