import { useMemo, useState } from "react";

const API_BASE = "";

function usePreview(file) {
  return useMemo(() => {
    if (!file) return null;
    return URL.createObjectURL(file);
  }, [file]);
}

function ResultCard({ item }) {
  const imageUrl = `/image?path=${encodeURIComponent(item.image_path)}`;
  return (
    <div className="card">
      <div className="thumb">
        <img src={imageUrl} alt={item.label ?? "result"} loading="lazy" />
      </div>
      <div className="meta">
        <div className="label">{item.label ?? "unknown"}</div>
        <div className="score">score {item.score.toFixed(4)}</div>
        <div className="path">{item.image_path}</div>
      </div>
    </div>
  );
}

export default function App() {
  const [mode, setMode] = useState("text");
  const [query, setQuery] = useState("white flower");
  const [topK, setTopK] = useState(5);
  const [file, setFile] = useState(null);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const preview = usePreview(file);

  async function runSearch(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      let res;
      if (mode === "text") {
        const params = new URLSearchParams({ query, top_k: String(topK) });
        res = await fetch(`${API_BASE}/search?${params.toString()}`);
      } else {
        if (!file) throw new Error("Select an image first");
        const form = new FormData();
        form.append("file", file);
        const params = new URLSearchParams({ top_k: String(topK) });
        res = await fetch(`${API_BASE}/search/image?${params.toString()}`, {
          method: "POST",
          body: form
        });
      }

      if (!res.ok) {
        const text = await res.text();
        throw new Error(text || `Request failed: ${res.status}`);
      }
      const data = await res.json();
      setResults(data.results || []);
    } catch (err) {
      setError(err.message || "Request failed");
      setResults([]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <header className="hero">
        <div className="hero-inner">
          <div className="badge">Multimodal Image Search</div>
          <h1>Find flowers by meaning or by image</h1>
          <p>
            Search your dataset using natural language or a reference image. Powered
            by OpenCLIP + FAISS running locally.
          </p>
        </div>
      </header>

      <section className="panel">
        <div className="tabs">
          <button
            className={mode === "text" ? "tab active" : "tab"}
            onClick={() => setMode("text")}
            type="button"
          >
            Text search
          </button>
          <button
            className={mode === "image" ? "tab active" : "tab"}
            onClick={() => setMode("image")}
            type="button"
          >
            Image search
          </button>
        </div>

        <form className="controls" onSubmit={runSearch}>
          {mode === "text" ? (
            <input
              className="input"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="white tulip, small yellow flower, sunflower"
            />
          ) : (
            <label className="upload">
              <input
                type="file"
                accept="image/*"
                onChange={(e) => setFile(e.target.files?.[0] ?? null)}
              />
              <div className="upload-ui">
                <div className="upload-title">Choose an image</div>
                <div className="upload-sub">JPG, PNG, WEBP</div>
              </div>
              {preview ? (
                <img className="upload-preview" src={preview} alt="preview" />
              ) : null}
            </label>
          )}

          <div className="row">
            <label className="field">
              <span>Top K</span>
              <input
                className="input small"
                type="number"
                min={1}
                max={20}
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
              />
            </label>
            <button className="button" type="submit" disabled={loading}>
              {loading ? "Searching..." : "Search"}
            </button>
          </div>
        </form>

        {error ? <div className="error">{error}</div> : null}
      </section>

      <section className="results">
        <div className="results-head">
          <h2>Results</h2>
          <div className="count">{results.length} matches</div>
        </div>
        <div className="grid">
          {results.map((item, i) => (
            <ResultCard key={`${item.image_path}-${i}`} item={item} />
          ))}
        </div>
      </section>
    </div>
  );
}
