import { useEffect, useState } from "react";
import { ResponsiveContainer, BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";
import Chat from "./chat";
import { API } from "./api";

function useApi(path) {
  const [result, setResult] = useState({});
  useEffect(() => {
    let active = true;
    fetch(API + path)
      .then((r) => { if (!r.ok) throw new Error(); return r.json(); })
      .then((data) => active && setResult({ data }))
      .catch(() => active && setResult({ error: "Could not load data. Please check the API server." }));
    return () => { active = false; };
  }, [path]);
  return result;
}

function Select({ label, value, onChange, options }) {
  return (
    <label>{label}<br />
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map(([v, text]) => <option key={v} value={v}>{text}</option>)}
      </select>
    </label>
  );
}

const seasons = [["", "All"], [1, "Spring"], [2, "Summer"], [3, "Fall"], [4, "Winter"]];
const days = [["", "All"], [1, "Working"], [0, "Non-working"]];
const weathers = [["", "All"], [1, "Clear"], [2, "Mist"], [3, "Light rain"], [4, "Heavy rain"]];


function DemandHeatmap({ values }) {
  const names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const lookup = new Map(values.map(v => [v.day + ":" + v.hour, v.count]));
  const max = Math.max(1, ...values.map(v => v.count));
  return (
    <div className="card">
      <h3>Average rentals by weekday and hour</h3>
      <p>Each cell shows the mean rentals per recorded hour. Darker cells indicate higher demand.</p>
      <div className="heatmap-scroll">
        <div className="heatmap">
          <span></span>{Array.from({length: 24}, (_, h) => <span key={h}>{h}</span>)}
          {names.map((day, d) => <div className="heatmap-row" key={day}>
            <span>{day}</span>
            {Array.from({length: 24}, (_, hour) => {
              const value = lookup.get(d + ":" + hour);
              const label = day + " " + hour + ":00 — " + (value == null ? "No data" : value + " rentals/hour");
              return <span key={hour} className="heat-cell" title={label} aria-label={label}
                style={{backgroundColor: value == null ? "#e5e7eb" : "rgba(17, 94, 137, " + (0.12 + 0.88 * value / max) + ")"}} />;
            })}
          </div>)}
        </div>
      </div>
    </div>
  );
}

function Overview() {
  const [f, setF] = useState({ season: "", workingday: "", weather: "", start: "", end: "" });
  const set = (key) => (value) => setF({ ...f, [key]: value });
  const query = new URLSearchParams(Object.entries(f).filter(([, v]) => v !== ""));
  const { data, error } = useApi("/summary?" + query);
  return (
    <>
      <div className="row">
        <Select label="Season" value={f.season} onChange={set("season")} options={seasons} />
        <Select label="Day" value={f.workingday} onChange={set("workingday")} options={days} />
        <Select label="Weather" value={f.weather} onChange={set("weather")} options={weathers} />
        <label>From<br /><input type="date" value={f.start} onChange={(e) => set("start")(e.target.value)} /></label>
        <label>To<br /><input type="date" value={f.end} onChange={(e) => set("end")(e.target.value)} /></label>
      </div>
      {error && <p>{error}</p>}
      {data && !data.kpis && <p>No data matches these filters.</p>}
      {data?.kpis && (
        <>
          <div className="row">
            {Object.entries(data.kpis).map(([key, value]) => (
              <div className="card" key={key}>{key.replaceAll("_", " ")}<h2>{value}</h2></div>
            ))}
          </div>
          <div className="card">
            <h3>Average rentals by hour</h3>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={data.hourly}>
                <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="hour" /><YAxis /><Tooltip />
                <Bar dataKey="count" fill="#2874a6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="card">
            <h3>Total rentals by month</h3>
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={data.monthly}>
                <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="month" /><YAxis /><Tooltip />
                <Line dataKey="count" stroke="#c0392b" />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {data.day_types && <div className="card">
            <h3>Hourly demand on working and non-working days</h3>
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={data.day_types}>
                <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="hour" /><YAxis /><Tooltip />
                <Line dataKey="working" name="Working days" stroke="#2874a6" dot={false} />
                <Line dataKey="non_working" name="Non-working days" stroke="#c0392b" dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>}
          {data.weather_averages && <div className="card">
            <h3>Average rentals by weather</h3>
            <p>Weather categories can have very different sample sizes. Hover over a bar for the average.</p>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={data.weather_averages}>
                <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="weather" /><YAxis /><Tooltip />
                <Bar dataKey="count" name="Rentals per hour" fill="#2874a6" />
              </BarChart>
            </ResponsiveContainer>
            <p>{data.weather_averages.map(w => w.weather + ": " + w.hours + (w.hours === 1 ? " hour" : " hours")).join(" · ")}</p>
          </div>}
          {data.heatmap && <DemandHeatmap values={data.heatmap} />}
        </>
      )}
    </>
  );
}

function Records() {
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState("datetime");
  const [desc, setDesc] = useState("false");
  const [page, setPage] = useState(1);
  const query = new URLSearchParams({ search, sort_by: sort, descending: desc, page });
  const { data, error } = useApi("/records?" + query);
  const columns = ["datetime", "season", "weather", "temp", "humidity", "count"];
  const pages = data ? Math.max(1, Math.ceil(data.total / 20)) : 1;
  return (
    <>
      <div className="row">
        <input placeholder="Search date e.g. 2012-06" value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1); }} />
        <Select label="Sort" value={sort} onChange={setSort}
          options={["datetime", "count", "temp", "humidity"].map((s) => [s, s])} />
        <Select label="Order" value={desc} onChange={setDesc} options={[["false", "Ascending"], ["true", "Descending"]]} />
        <button disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button>
        <span>Page {page} of {pages}</span>
        <button disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</button>
      </div>
      {error && <p>{error}</p>}
      <table>
        <thead><tr>{columns.map((c) => <th key={c}>{c}</th>)}</tr></thead>
        <tbody>
          {data?.rows.map((row) => <tr key={row.datetime}>{columns.map((c) => <td key={c}>{row[c]}</td>)}</tr>)}
        </tbody>
      </table>
    </>
  );
}

function Predict() {
  const [input, setInput] = useState({ holiday: 0, workingday: 1, weather: 1, temp: 28, humidity: 50, windspeed: 10, hour: 17, month: 6, year: 2012 });
  const [result, setResult] = useState("");
  async function submit() {
    try {
      const body = Object.fromEntries(Object.entries(input).map(([k, v]) => [k, Number(v)]));
      const r = await fetch(API + "/predict", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      if (!r.ok) throw new Error();
      setResult((await r.json()).predicted_rentals + " cycles (model estimate)");
    } catch {
      setResult("Prediction failed. Please check the values and server.");
    }
  }
  return (
    <div className="card">
      <div className="row">
        {Object.keys(input).map((key) => (
          <label key={key}>{key}<br />
            <input type="number" value={input[key]} onChange={(e) => { setInput({ ...input, [key]: e.target.value }); setResult(""); }} />
          </label>
        ))}
      </div>
      <button onClick={submit}>Predict</button>
      <h2>{result}</h2>
      <p>Linear Regression: MAE 98.5, RMSE 131.3, R² 0.64. This is a model estimate, not a live forecast.</p>
    </div>
  );
}


function About() {
  return <div className="card">
    <h2>About and methodology</h2>
    <p>CampusCycle explores historical hourly rentals from the Kaggle Bike Sharing Demand training dataset.</p>
    <p>The analysis checks missing values and duplicate timestamps. Unusual zero humidity and wind speed readings remain in the data and are documented in the EDA notebook.</p>
    <p>The regression uses calendar and weather features. The first 80% of chronological records train the model and the last 20% evaluate it. Estimates reflect historical patterns and cannot account for every rush-hour interaction.</p>
    <p><a href="https://www.kaggle.com/competitions/bike-sharing-demand/data">Dataset source</a></p>
  </div>;
}

const pages = { Overview, "Explore Data": Records, Predictions: Predict, Assistant: Chat, About };

export default function App() {
  const [page, setPage] = useState("Overview");
  const Page = pages[page];
  return (
    <>
      <h1>CampusCycle Demand Intelligence</h1>
      <nav>{Object.keys(pages).map((p) => <button key={p} onClick={() => setPage(p)}>{p}</button>)}</nav>
      <Page />
    </>
  );
}