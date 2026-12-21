import React, {useEffect, useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';

async function request(path, options = {}) {
  const response = await fetch(path, {...options, signal: AbortSignal.timeout(30000)});
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(typeof payload.detail === 'string' ? payload.detail : `Request failed (${response.status})`);
  }
  return response.json();
}

function Chart({rows}) {
  const node = useRef(null);
  useEffect(() => {
    const element = node.current;
    let disposed = false;
    let plot;
    import('plotly.js-basic-dist-min').then(({default: Plotly}) => {
      if (disposed) return;
      plot = Plotly;
      const counts = rows.filter(([, value]) => typeof value === 'number');
      Plotly.react(element, [{type: 'bar', x: counts.map(([group]) => String(group)),
        y: counts.map(([, value]) => value), marker: {color: '#287468'}}],
      {height: 320, margin: {t: 20, r: 30, l: 60, b: 70}, xaxis: {type: 'category'}},
      {responsive: true, displaylogo: false});
    }).catch(() => {
      if (!disposed) element.textContent = 'Chart unavailable. Results are shown in the table.';
    });
    return () => {
      disposed = true;
      plot?.purge(element);
    };
  }, [rows]);
  return <div ref={node} aria-label="Result bar chart" />;
}

function App() {
  const [question, setQuestion] = useState('');
  const [planner, setPlanner] = useState('rules');
  const [session, setSession] = useState();
  const [result, setResult] = useState();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function search(event) {
    event.preventDefault();
    if (!question.trim() || busy) return;
    setBusy(true);
    setError('');
    setResult(undefined);
    try {
      const current = session || (await request('/sessions', {method: 'POST'})).session_id;
      setSession(current);
      setResult(await request(`/sessions/${current}/query`, {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({question: question.trim(), planner}),
      }));
    } catch (cause) {
      setError(cause.message);
      if (cause.message === 'Unknown or expired session') setSession(undefined);
    } finally {
      setBusy(false);
    }
  }

  async function downloadReport() {
    setError('');
    try {
      const report = await request(`/sessions/${session}/report`);
      const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], {type: 'application/json'}));
      const link = document.createElement('a');
      link.href = url;
      link.download = 'insightos-report.json';
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (cause) {
      setError(cause.message);
      if (cause.message === 'Unknown or expired session') setSession(undefined);
    }
  }

  return <main>
    <header><p className="brand">InsightOS</p><h1>Explore your dataset</h1></header>
    <form onSubmit={search}>
      <label htmlFor="question">Question</label>
      <input id="question" autoComplete="off" value={question} maxLength={500}
        placeholder={'How many rows?'} onChange={event => setQuestion(event.target.value)} />
      <p className="help">For a filtered result, try average revenue by region where status = "paid".</p>
      <label htmlFor="planner">Planner</label>
      <select id="planner" value={planner} onChange={event => setPlanner(event.target.value)}>
        <option value="rules">Rules</option>
        <option value="local">Local Ollama</option>
      </select>
      <div className="actions">
        <button disabled={busy || !question.trim()}>{busy ? 'Running…' : 'Run query'}</button>
        <button type="button" className="secondary" disabled={!session || busy} onClick={downloadReport}>Download report</button>
      </div>
    </form>
    {error && <p role="alert">{error}</p>}
    {result && <section aria-live="polite">
      <h2>Results</h2>
      {result.truncated && <p>Showing the first {result.rows.length} rows.</p>}
      {result.rows.length ? <div className="scroll"><table>
        <thead><tr>{result.columns.map(column => <th scope="col" key={column}>{column}</th>)}</tr></thead>
        <tbody>{result.rows.map((row, i) => <tr key={i}>
          {row.map((value, j) => <td key={j}>{value == null ? '—' : String(value)}</td>)}
        </tr>)}</tbody>
      </table></div> : <p>No rows match.</p>}
      {result.columns.length === 2 && result.columns[0] === 'group_key' &&
        result.rows.some(([, value]) => typeof value === 'number') && <Chart rows={result.rows} />}
      <details><summary>Interpreted query</summary><pre>{JSON.stringify({
        planner: result.planner || 'rules', ...result.plan,
      }, null, 2)}</pre></details>
    </section>}
  </main>;
}

createRoot(document.getElementById('root')).render(<App />);
