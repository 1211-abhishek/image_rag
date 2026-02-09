import { useMemo, useState } from "react";

const API_BASE = "";

function usePreview(file) {
  return useMemo(() => {
    if (!file) return null;
    return URL.createObjectURL(file);
  }, [file]);
}

function KeyValue({ label, value }) {
  if (value === null || value === undefined || value === "") return null;
  return (
    <div className="kv-row">
      <span className="kv-label">{label}</span>
      <span className="kv-value">{value}</span>
    </div>
  );
}

function ResultCard({ item, onShowMore }) {
  const imageUrl = `/image?path=${encodeURIComponent(item.image_path)}`;
  const product = item.metadata?.product ?? {};
  const imageUrls = item.metadata?.product?.image_urls ?? [];
  const imageUrlList = Array.isArray(imageUrls) ? imageUrls : [];
  return (
    <div className="card">
      <div className="thumb">
        <img src={imageUrl} alt={item.label ?? "result"} loading="lazy" />
      </div>
      <div className="meta">
        <div className="label">{product.title || item.label || "unknown"}</div>
        <div className="brand">{product.brand || "Unknown brand"}</div>
        <div className="price-row">
          <span className="price">{product.formatted_price || product.price || "N/A"}</span>
          <span className={`status ${product.availability ? "in" : "out"}`}>
            {product.availability || "Unknown"}
          </span>
        </div>
        <div className="crumbs">{product.breadcrumbs || product.gender || ""}</div>
        <div className="score">score {item.score.toFixed(4)}</div>
        <div className="path">{item.image_path}</div>
        {product.url ? (
          <a className="link" href={product.url} target="_blank" rel="noreferrer">
            View product
          </a>
        ) : null}
        {imageUrlList.length ? (
          <div className="thumb-list">
            {imageUrlList.slice(0, 4).map((url, idx) => (
              <img
                key={`${item.image_path}-thumb-${idx}`}
                src={url}
                alt="product alternate"
                loading="lazy"
              />
            ))}
          </div>
        ) : null}
        <button
          className="more-button"
          type="button"
          onClick={() => onShowMore(item)}
        >
          Show more info
        </button>
      </div>
    </div>
  );
}

export default function App() {
  const [mode, setMode] = useState("text");
  const [query, setQuery] = useState("red scarf");
  const [topK, setTopK] = useState(5);
  const [file, setFile] = useState(null);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activeItem, setActiveItem] = useState(null);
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
      {activeItem ? (
        <div className="modal-overlay" onClick={() => setActiveItem(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div>
                <div className="modal-title">
                  {activeItem.metadata?.product?.title || activeItem.label || "Details"}
                </div>
                <div className="modal-sub">
                  {activeItem.metadata?.product?.brand || "Unknown brand"}
                </div>
              </div>
              <button
                className="modal-close"
                type="button"
                onClick={() => setActiveItem(null)}
              >
                Close
              </button>
            </div>
            <div className="modal-body">
              <div className="kv">
                <KeyValue label="Item ID" value={activeItem.metadata?.product?.item_id} />
                <KeyValue label="SKU" value={activeItem.metadata?.product?.sku} />
                <KeyValue label="Condition" value={activeItem.metadata?.product?.condition} />
                <KeyValue label="Gender" value={activeItem.metadata?.product?.gender} />
                <KeyValue label="Currency" value={activeItem.metadata?.product?.currency} />
                <KeyValue label="Price" value={activeItem.metadata?.product?.formatted_price} />
                <KeyValue label="Availability" value={activeItem.metadata?.product?.availability} />
                <KeyValue label="Image File" value={activeItem.metadata?.image_file} />
                <KeyValue label="Image Index" value={activeItem.metadata?.image_index} />
                <KeyValue label="Image URL" value={activeItem.metadata?.image_url} />
                <KeyValue label="Scraped At" value={activeItem.metadata?.product?.scraped_at} />
                <KeyValue label="Unique ID" value={activeItem.metadata?.product?.uniq_id} />
                <KeyValue label="Description" value={activeItem.metadata?.product?.description} />
                <KeyValue label="Breadcrumbs" value={activeItem.metadata?.product?.breadcrumbs} />
              </div>
            </div>
          </div>
        </div>
      ) : null}
      <header className="hero">
        <div className="hero-inner">
          <div className="badge">Multimodal Product Search</div>
          <h1>Find products by meaning or by image</h1>
          <p>
            Search your catalog using natural language or a reference image. Powered
            by OpenCLIP + FAISS running locally with metadata in MongoDB.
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
              placeholder="red scarf, wool coat, kids knitwear"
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
            <ResultCard
              key={`${item.image_path}-${i}`}
              item={item}
              onShowMore={setActiveItem}
            />
          ))}
        </div>
      </section>
    </div>
  );
}
