import DiagnosisAnalysis from "./DiagnosisAnalysis";
import { useEffect, useMemo, useState, useRef } from "react";
import {
  LayoutDashboard, ScanSearch, Layers3, History, ChartNoAxesCombined,
  Sprout, Info, Bell, Search, ChevronDown, ArrowUpRight, Activity,
  Upload, Camera, FileDown, MoreHorizontal, CheckCircle2, ShieldCheck,
  Menu, X, Leaf, Image as ImageIcon, RefreshCw, AlertTriangle,
  Clock3, Trash2, Microscope, ThermometerSun, Droplets, BookOpen,
  CircleHelp, Database, BrainCircuit, FileImage, Filter, Download
} from "lucide-react";
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip,
  CartesianGrid, PieChart, Pie, Cell, BarChart, Bar, Legend
} from "recharts";
import "./App.css";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

const navigation = [
  ["Dashboard", LayoutDashboard],
  ["AI Diagnosis", ScanSearch],
  ["Batch Diagnosis", Layers3],
  ["Scan History", History],
  ["Model Analytics", ChartNoAxesCombined],
  ["Treatment & Monitoring", Sprout],
  ["About AgriScan", Info]
];

const demoActivity = [
  { filename: "apple_scab_01.jpg", prediction: "Apple Scab", scab_probability: 86.2, healthy_probability: 13.8, created_at: "Sample record", demo: true },
  { filename: "healthy_apple.jpg", prediction: "Healthy", scab_probability: 0, healthy_probability: 100, created_at: "Sample record", demo: true }
];

function percent(v) {
  const n = Number(v);
  return Number.isFinite(n) ? `${n.toFixed(1)}%` : "â€”";
}

function probability(record) {
  return Number(record.prediction === "Apple Scab"
    ? record.scab_probability : record.healthy_probability) || 0;
}

function normalizeRecord(r, i) {
  return {
    ...r,
    id: r.id ?? r.filename ?? r.file_name ?? `scan-${i}`,
    filename: r.filename ?? r.file_name ?? r.image_name ?? "Uploaded image",
    prediction: r.prediction ?? r.result ?? "Unknown",
    healthy_probability: Number(r.healthy_probability ?? r.healthy ?? 0),
    scab_probability: Number(r.scab_probability ?? r.apple_scab_probability ?? r.scab ?? 0),
    created_at: r.created_at ?? r.timestamp ?? r.date ?? "Date unavailable"
  };
}

function App() {
  const fileInputRef = useRef(null);
  const [page, setPage] = useState("Dashboard");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [apiOnline, setApiOnline] = useState(false);
  const [health, setHealth] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("All");
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [batchFiles, setBatchFiles] = useState([]);
  const [batchResults, setBatchResults] = useState([]);
  const [batchProgress, setBatchProgress] = useState(0);
  const [batchBusy, setBatchBusy] = useState(false);
  const [period, setPeriod] = useState("All records");

  async function refreshData() {
    try {
      const [h, m, r] = await Promise.all([
        fetch(`${API}/api/health`),
        fetch(`${API}/api/metrics`),
        fetch(`${API}/api/history`)
      ]);
      if (!h.ok || !m.ok || !r.ok) throw new Error("API returned an error");
      const healthData = await h.json();
      const metricsData = await m.json();
      const historyData = await r.json();
      setHealth(healthData);
      setMetrics(metricsData);
      setRecords((historyData.records || []).map(normalizeRecord));
      setApiOnline(true);
      setError("");
    } catch {
      setApiOnline(false);
      setError("Python API is not reachable. Start the AgriScan API on port 8000.");
    }
  }

  useEffect(() => {
    refreshData();
    const timer = setInterval(refreshData, 15000);
    return () => clearInterval(timer);
  }, []);

  function selectFile(selected) {
    if (!selected) return;
    if (!selected.type.startsWith("image/")) {
      setError("Please choose a valid image file.");
      return;
    }
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setResult(null);
    setError("");
  }

  async function analyzeImage(selected = file) {
    if (!selected) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const form = new FormData();
      form.append("file", selected);
      const response = await fetch(`${API}/api/predict`, {
        method: "POST",
        body: form
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Prediction failed");
      setResult(data);
      await refreshData();
    } catch (e) {
      setError(e.message || "Unable to analyze this image.");
    } finally {
      setLoading(false);
    }
  }

  async function analyzeBatch() {
    if (!batchFiles.length) return;
    setBatchBusy(true);
    setBatchResults([]);
    setBatchProgress(0);
    const output = [];
    for (let i = 0; i < batchFiles.length; i++) {
      const f = batchFiles[i];
      try {
        const form = new FormData();
        form.append("file", f);
        const response = await fetch(`${API}/api/predict`, { method: "POST", body: form });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Prediction failed");
        output.push({ ...data, filename: f.name, ok: true });
      } catch (e) {
        output.push({ filename: f.name, error: e.message, ok: false });
      }
      setBatchResults([...output]);
      setBatchProgress(Math.round(((i + 1) / batchFiles.length) * 100));
    }
    await refreshData();
    setBatchBusy(false);
  }

  const filteredRecords = useMemo(() => records.filter(r => {
    const q = query.trim().toLowerCase();
    const searchable = `${r.filename} ${r.prediction} ${r.created_at}`.toLowerCase();
    const matchesQuery = !q || searchable.includes(q);
    const matchesFilter = filter === "All" || r.prediction === filter;
    return matchesQuery && matchesFilter;
  }), [records, query, filter]);

  const chartDates = useMemo(() => records
    .map(r => new Date(String(r.created_at || "").replace(" ", "T")))
    .filter(d => !Number.isNaN(d.getTime())), [records]);

  const isSingleDay = useMemo(
    () => new Set(chartDates.map(d => d.toDateString())).size === 1,
    [chartDates]
  );

  const chartData = useMemo(() => {
    if (!chartDates.length) return [];
    if (isSingleDay) {
      const hours = Array.from({length: 24}, (_, hour) => ({
        day: new Date(2000, 0, 1, hour).toLocaleTimeString("en-IN",
          {hour: "numeric", hour12: true}).toLowerCase(),
        scans: 0
      }));
      records.forEach(r => {
        const d = new Date(String(r.created_at || "").replace(" ", "T"));
        if (!Number.isNaN(d.getTime())) hours[d.getHours()].scans++;
      });
      return hours;
    }
    const groups = {};
    records.forEach(r => {
      const d = new Date(String(r.created_at || "").replace(" ", "T"));
      if (Number.isNaN(d.getTime())) return;
      const key = d.toLocaleDateString("en-IN", {day:"2-digit", month:"short"});
      groups[key] = (groups[key] || 0) + 1;
    });
    return Object.entries(groups).map(([day, scans]) => ({day, scans})).slice(-14);
  }, [records, chartDates, isSingleDay]);

  const scabCount = metrics?.apple_scab ?? records.filter(r => r.prediction === "Apple Scab").length;
  const healthyCount = metrics?.healthy ?? records.filter(r => r.prediction === "Healthy").length;
  const totalScans = metrics?.total_scans ?? records.length;
  const distribution = [
    { name: "Healthy", value: healthyCount, color: "#72e6b0" },
    { name: "Apple Scab", value: scabCount, color: "#f18d9a" }
  ];

  function downloadCSV(rows, filename) {
    if (!rows.length) return;
    const columns = ["filename", "prediction", "healthy_probability", "scab_probability", "created_at"];
    const csv = [columns.join(","), ...rows.map(r =>
      columns.map(k => `"${String(r[k] ?? "").replaceAll('"', '""')}"`).join(",")
    )].join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  const title = page === "Dashboard" ? "Your orchard at a glance" : page;

  return (
    <div className="app-shell" data-page={page.toLowerCase().replaceAll(" ", "-")}>
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><Leaf size={23}/></div>
          <div><strong>AgriScan</strong><span>APPLE LEAF INTELLIGENCE</span></div>
          <button className="mobile-close" onClick={() => setMobileOpen(false)}><X/></button>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <nav>
          {navigation.map(([label, Icon]) => (
            <button key={label} className={`nav-link ${page === label ? "active" : ""}`}
              onClick={() => { setPage(label); setMobileOpen(false); }}>
              <Icon size={18}/><span>{label}</span>
              {label === "AI Diagnosis" && <span className="nav-dot"/>}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="model-card">
            <div className="model-heading"><span className={`pulse ${apiOnline ? "" : "offline"}`}/>{apiOnline ? "MODEL ONLINE" : "API OFFLINE"}</div>
            <strong>{health?.model || "SVM Â· RBF Kernel"}</strong>
            <div className="model-meta"><span>{health?.classes?.length || 2} classes</span><span>{health?.features || 16} features</span></div>
            <div className="model-bar"><i/></div>
          </div>
          <div className="profile">
            <div className="avatar">A</div>
            <div><strong>AgriScan Workspace</strong><span>Local environment</span></div>
            <MoreHorizontal size={18}/>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <button className="mobile-menu" onClick={() => setMobileOpen(true)}><Menu/></button>
          <div className="breadcrumb"><span>Workspace</span><b>/</b><strong>{page}</strong></div>
          <div className="top-actions">
            <div className="search-box"><Search size={16}/><input placeholder="Search filename, label, or date..." value={query} onChange={e => setQuery(e.target.value)}/></div>
            <button className="top-export-button" title="Export all scan records as CSV" onClick={() => downloadCSV(records, "agriscan_history.csv")}><FileDown size={16}/><span>Export CSV</span></button>
            <button className="icon-button" title="Refresh data" onClick={refreshData}><RefreshCw size={17}/></button>
            <div className="user-chip"><div className="avatar">A</div><span>Ashwini</span><ChevronDown size={15}/></div>
          </div>
        </header>

        {!apiOnline && <div className="api-warning"><AlertTriangle size={16}/>{error || "Connecting to AgriScan API..."}</div>}

        {page === "Dashboard" && <div className="content">
          <section className="welcome-row">
            <div><div className="eyebrow"><span className="eyebrow-line"/> APPLE LEAF INTELLIGENCE</div>
              <h1>Your orchard at a glance <span className="wave">âœ¦</span></h1>
              <p>Live insights from your AgriScan diagnosis records.</p>
            </div>
            <button className="primary-button" onClick={() => setPage("AI Diagnosis")}><ScanSearch size={17}/> New diagnosis <ArrowUpRight size={16}/></button>
          </section>
          <section className="metric-grid">
            <Metric label="Total scans" value={totalScans} note="Saved diagnosis records" icon={ScanSearch} color="mint"/>
            <Metric label="Healthy leaves" value={healthyCount} note="Classified as healthy" icon={ShieldCheck} color="green"/>
            <Metric label="Apple Scab" value={scabCount} note="Classified as scab" icon={Activity} color="rose"/>
            <Metric label="Scab rate" value={totalScans ? percent(scabCount / totalScans * 100) : "â€”"} note="Among recorded scans" icon={ChartNoAxesCombined} color="violet"/>
          </section>
          <section className="dashboard-grid">
            <div className="glass-panel trend-panel">
              <div className="panel-heading"><div><span className="eyebrow">PERFORMANCE</span><h2>Scan activity</h2><p>{isSingleDay ? "Hourly scan volume ? single-day view" : "Saved diagnoses over time"}</p></div><button className="select-chip" onClick={refreshData}>Refresh <RefreshCw size={14}/></button></div>
              <div className="chart-wrap">
                {chartData.length ? <ResponsiveContainer width="100%" height="100%"><BarChart data={chartData}><CartesianGrid stroke="#ffffff" strokeOpacity={0.08} vertical={false}/><XAxis dataKey="day" interval={isSingleDay ? 2 : 0} tick={{fill:"#a0b8aa",fontSize:11}} axisLine={false} tickLine={false}/><YAxis allowDecimals={false} tick={{fill:"#a0b8aa",fontSize:11}} axisLine={false} tickLine={false}/><Tooltip cursor={{fill:"#ffffff0a"}} contentStyle={{background:"#07170f",border:"1px solid #238653",borderRadius:10,color:"#fff"}}/><Bar dataKey="scans" name={isSingleDay ? "Scans per hour" : "Scans per day"} fill="#39d98a" radius={[5,5,0,0]} maxBarSize={24}/></BarChart></ResponsiveContainer> : <Empty text="Your scan activity will appear here after your first diagnosis."/>}
              </div>
              <div className="chart-footer"><span><i className="legend-dot mint-dot"/> Saved scans</span><strong>{totalScans} <small>total records</small></strong></div>
            </div>
            <div className="glass-panel distribution-panel">
              <div className="panel-heading"><div><span className="eyebrow">CLASSIFICATION</span><h2>Disease distribution</h2><p>Based on saved scans</p></div></div>
              {totalScans ? <div className="donut-wrap"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={distribution} dataKey="value" nameKey="name" innerRadius={66} outerRadius={91} paddingAngle={5} stroke="none">{distribution.map(d=><Cell key={d.name} fill={d.color}/>)}</Pie><Tooltip/></PieChart></ResponsiveContainer><div className="donut-center"><strong>{totalScans}</strong><span>Total scans</span></div></div> : <Empty text="No classification data yet."/>}
              <div className="distribution-legend"><div><i className="legend-dot mint-dot"/>Healthy <strong>{totalScans ? percent(healthyCount/totalScans*100) : "0%"}</strong></div><div><i className="legend-dot rose-dot"/>Apple Scab <strong>{totalScans ? percent(scabCount/totalScans*100) : "0%"}</strong></div></div>
            </div>
          </section>
          <section className="bottom-grid">
            <div className="glass-panel recent-panel">
              <div className="panel-heading"><div><span className="eyebrow">RECENT ACTIVITY</span><h2>Latest scans</h2><p>Most recent saved classifications</p></div><button className="text-button" onClick={() => setPage("Scan History")}>View all <ArrowUpRight size={15}/></button></div>
              <RecordTable rows={filteredRecords.slice(0,5)}/>
            </div>
            <div className="glass-panel quick-panel">
              <div className="panel-heading"><div><span className="eyebrow">QUICK ACTIONS</span><h2>Start something</h2><p>Jump into your workflow</p></div></div>
              <QuickAction icon={ScanSearch} title="Analyze a leaf" detail="Upload an image for diagnosis" onClick={()=>setPage("AI Diagnosis")}/>
              <QuickAction icon={Layers3} title="Batch analysis" detail="Process multiple leaf images" onClick={()=>setPage("Batch Diagnosis")}/>
              <QuickAction icon={ChartNoAxesCombined} title="Model performance" detail="Explore model information" onClick={()=>setPage("Model Analytics")}/>
              <div className="insight-note"><Activity size={16}/><span><strong>Model status</strong> {apiOnline ? "Your Python model API is responding." : "Waiting for the Python API connection."}</span></div>
            </div>
          </section>
          <Footer/>
        </div>}

        {page === "AI Diagnosis" && <div className="content section-content">
          <SectionHero kicker="IMAGE DIAGNOSTICS" title="AI disease diagnosis" subtitle="Upload or capture an apple leaf image and run your trained SVM model."/>
          <div className="diagnosis-layout">
            <div className="glass-panel upload-panel">
              <div className="panel-heading"><div><span className="eyebrow">SPECIMEN INPUT</span><h2>Upload leaf image</h2><p>JPG, PNG or WEBP Â· RGB image</p></div></div>
              <label className="dropzone">
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  onChange={e=>{
                    const selected = e.target.files?.[0];
                    if (selected) selectFile(selected);
                    e.target.value = "";
                  }}
                />
                {preview ? <img src={preview} alt="Selected apple leaf"/> : <><div className="upload-icon"><Upload size={25}/></div><strong>Drop your leaf image here</strong><span>or click to browse files</span></>}
              </label>
              {file && (
                <button
                  type="button"
                  className="secondary-button replace-image-button"
                  onClick={() => fileInputRef.current?.click()}
                >
                  <Upload size={15}/> Upload another image
                </button>
              )}
              {file && <div className="file-row"><ImageIcon size={17}/><span>{file.name}</span><CheckCircle2 size={17}/><button className="clear-file" onClick={()=>{setFile(null);setPreview("");setResult(null)}}><X size={15}/></button></div>}
              <div className="button-row">
                <button className="primary-button full-button" disabled={!file || loading || !apiOnline} onClick={()=>analyzeImage()}>{loading ? <RefreshCw className="spin"/> : <ScanSearch size={17}/>} {loading ? "Analyzing specimen..." : "Run AI diagnosis"}</button>
              </div>
              <p className="fine-print">Your image is sent to the local AgriScan API for model inference and is not uploaded to a public service.</p>
            </div>
            <div className="glass-panel guidance-panel">
              <span className="eyebrow">PHOTO GUIDANCE</span><h2>Get a clearer screening result</h2>
              {["Photograph one apple leaf clearly","Use natural, even lighting","Keep the leaf in focus","Avoid heavy shadows and blur"].map(x=><div className="guide-item" key={x}><CheckCircle2/>{x}</div>)}
              <div className="notice"><ShieldCheck size={18}/> AgriScan screens for Healthy and Apple Scab only. Predictions are not a definitive diagnosis.</div>
            </div>
          </div>
          {result && <div className="glass-panel report-panel">
            <div className="report-heading"><div><span className="eyebrow">ANALYSIS COMPLETE</span><h2>Diagnostic report</h2><p>{result.filename || file?.name}</p></div><span className={`status-pill ${result.prediction === "Healthy" ? "healthy" : "scab"}`}>{result.prediction}</span></div>
            <div className="report-grid">
              <div className="report-image">{preview && <img src={preview} alt="Analyzed leaf"/>}</div>
              <div className="report-result"><div className={`verdict ${result.prediction === "Healthy" ? "verdict-healthy" : "verdict-scab"}`}><span>MODEL CLASSIFICATION</span><strong>{result.prediction === "Healthy" ? "Likely Healthy" : "Likely Apple Scab"}</strong><b>{percent(Math.max(Number(result.healthy_probability),Number(result.scab_probability)))}</b><small>Model probability estimate</small></div>
                <Probability label="Healthy" value={result.healthy_probability}/>
                <Probability label="Apple Scab" value={result.scab_probability}/>
                <div className="notice">{result.prediction === "Healthy" ? "Continue routine monitoring of the plant." : "Inspect for olive-brown to dark lesions. Check nearby leaves and seek expert confirmation before treatment."}</div>
              </div>
            </div>
            <DiagnosisAnalysis
  result={result}
  imageUrl={preview}
  fileName={file?.name || "Uploaded image"}
/>
          </div>}
          <Footer/>
        </div>}

        {page === "Batch Diagnosis" && <div className="content section-content">
          <SectionHero kicker="MULTI-IMAGE WORKFLOW" title="Batch diagnosis" subtitle="Analyze multiple apple leaf images sequentially using your trained model."/>
          <div className="glass-panel batch-panel">
            <label className="dropzone batch-drop"><input type="file" accept="image/png,image/jpeg,image/webp" multiple onChange={e=>{setBatchFiles(Array.from(e.target.files||[]));setBatchResults([])}}/><div className="upload-icon"><Layers3 size={25}/></div><strong>{batchFiles.length ? `${batchFiles.length} images selected` : "Choose multiple leaf images"}</strong><span>Click to browse Â· Up to 20 images recommended</span></label>
            <div className="button-row"><button className="primary-button" disabled={!batchFiles.length || batchBusy || !apiOnline} onClick={analyzeBatch}>{batchBusy ? <RefreshCw className="spin"/> : <ScanSearch/>} {batchBusy ? `Analyzing ${batchProgress}%` : "Analyze batch"}</button><button className="secondary-button" onClick={()=>{setBatchFiles([]);setBatchResults([])}}>Clear selection</button></div>
            {batchBusy && <div className="progress-track"><i style={{width:`${batchProgress}%`}}/></div>}
          </div>
          {batchResults.length > 0 && <BatchReport
            rows={batchResults.map(normalizeRecord)}
            onExport={() => downloadCSV(
              batchResults.filter(x => x.ok).map(normalizeRecord),
              "agriscan_batch.csv"
            )}
          />}
          <Footer/>
        </div>}

        {page === "Scan History" && <div className="content section-content">
          <SectionHero kicker="ORCHARD RECORDS" title="Scan history" subtitle="Search and review your saved diagnosis records."/>
          <div className="history-controls glass-panel"><div className="history-search"><Search size={17}/><input placeholder="Search filename..." value={query} onChange={e=>setQuery(e.target.value)}/></div><select value={filter} onChange={e=>setFilter(e.target.value)}><option>All</option><option>Healthy</option><option>Apple Scab</option></select><button className="secondary-button" onClick={()=>downloadCSV(filteredRecords,"agriscan_history.csv")}><FileDown size={15}/> Export CSV</button><button className="icon-button" onClick={refreshData}><RefreshCw size={16}/></button></div>
          <div className="metric-grid compact-metrics"><Metric label="Total records" value={records.length} icon={History} color="mint"/><Metric label="Healthy" value={healthyCount} icon={ShieldCheck} color="green"/><Metric label="Apple Scab" value={scabCount} icon={Activity} color="rose"/><Metric label="Filtered results" value={filteredRecords.length} icon={Filter} color="violet"/></div>
          <div className="glass-panel recent-panel"><div className="panel-heading"><div><span className="eyebrow">SAVED DIAGNOSES</span><h2>All scan records</h2><p>Records stored in your local SQLite database</p></div></div><RecordTable rows={filteredRecords}/></div>
          <Footer/>
        </div>}

        {page === "Model Analytics" && <div className="content section-content">
  <SectionHero kicker="MODEL TRANSPARENCY" title="Model analytics"
    subtitle="Explore model architecture, evaluation metrics, feature engineering and actual scan distribution."/>

  <div className="metric-grid">
    <Metric label="Algorithm" value="SVM · RBF" icon={BrainCircuit} color="mint"/>
    <Metric label="Input features" value={health?.features || 16} icon={Activity} color="green"/>
    <Metric label="Classes" value="2" icon={Leaf} color="rose"/>
    <Metric label="Recorded scans" value={totalScans} icon={Database} color="violet"/>
  </div>

  <div className="dashboard-grid">
    <div className="glass-panel trend-panel">
      <span className="eyebrow">MODEL EVALUATION</span>
      <h2>Performance comparison</h2>
      <p>Recorded cross-validation and image-level holdout metrics</p>
      <div className="evaluation-table-wrap">
        <table className="evaluation-table">
          <thead><tr><th>Metric</th><th>Cross-validation</th><th>Holdout</th></tr></thead>
          <tbody>
            {[
              ["Accuracy",97.03,95.60],
              ["Precision",94.02,90.77],
              ["Recall",95.43,93.65],
              ["F1 score",94.69,92.19],
              ["ROC-AUC",99.58,98.80]
            ].map(([name,cv,holdout]) => (
              <tr key={name}><td>{name}</td><td>{cv.toFixed(2)}%</td><td>{holdout.toFixed(2)}%</td></tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="notice">
        <AlertTriangle size={18}/>
        <span>Previously recorded project metrics. The holdout evaluation was image-level, not leaf-, tree- or orchard-level. The final model was retrained on the full dataset. Independent orchard-level validation is still required.</span>
      </div>
    </div>

    <div className="glass-panel distribution-panel">
      <span className="eyebrow">LIVE CLASS COUNTS</span>
      <h2>Saved scan distribution</h2>
      <p>Actual records from your SQLite scan history</p>
      {totalScans ? (
        <div className="donut-wrap">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie data={distribution} dataKey="value" innerRadius={60} outerRadius={88} paddingAngle={4}>
                {distribution.map(d=><Cell key={d.name} fill={d.color}/>)}
              </Pie>
              <Tooltip/>
            </PieChart>
          </ResponsiveContainer>
          <div className="donut-center"><strong>{totalScans}</strong><span>Scans</span></div>
        </div>
      ) : <Empty text="Run diagnoses to populate this chart."/>}
      <div className="distribution-legend">
        <div><i className="legend-dot mint-dot"/>Healthy <strong>{healthyCount}</strong></div>
        <div><i className="legend-dot rose-dot"/>Apple Scab <strong>{scabCount}</strong></div>
      </div>
      <div className="class-percentage-list">
        <div><span>Healthy share</span><strong>{totalScans ? (healthyCount/totalScans*100).toFixed(1) : "0.0"}%</strong></div>
        <div><span>Apple Scab share</span><strong>{totalScans ? (scabCount/totalScans*100).toFixed(1) : "0.0"}%</strong></div>
      </div>
    </div>
  </div>

  <div className="glass-panel recent-panel">
    <span className="eyebrow">FEATURE ENGINEERING</span>
    <h2>16-feature extraction pipeline</h2>
    <p>Handcrafted colour and texture descriptors extracted from each leaf image.</p>
    <div className="feature-groups">
      <div><strong>06</strong><span>RGB statistics</span></div>
      <div><strong>06</strong><span>HSV statistics</span></div>
      <div><strong>04</strong><span>GLCM texture</span></div>
    </div>
    <div className="feature-detail-grid">
      <div><h3>RGB features · 6</h3><p>R_mean · R_std</p><p>G_mean · G_std</p><p>B_mean · B_std</p></div>
      <div><h3>HSV features · 6</h3><p>H_sin · H_cos</p><p>S_mean · S_std</p><p>V_mean · V_std</p></div>
      <div><h3>GLCM features · 4</h3><p>Contrast</p><p>Homogeneity</p><p>Energy · Correlation</p></div>
    </div>
    <p className="fine-print">RGB channel means and standard deviations · Circular hue representation using sine and cosine · GLCM texture averaged across configured distances and angles.</p>
  </div>

  <div className="glass-panel recent-panel model-config-panel">
    <span className="eyebrow">MODEL CONFIGURATION</span>
    <h2>Training architecture</h2>
    <div className="model-config-grid">
      <div><span>Algorithm</span><strong>Support Vector Classifier</strong></div>
      <div><span>Kernel</span><strong>Radial Basis Function (RBF)</strong></div>
      <div><span>Regularization C</span><strong>10</strong></div>
      <div><span>Feature scaler</span><strong>StandardScaler</strong></div>
      <div><span>Class weighting</span><strong>Balanced</strong></div>
      <div><span>Probability estimates</span><strong>Enabled</strong></div>
      <div><span>Random state</span><strong>42</strong></div>
      <div><span>Training dataset</span><strong>PlantVillage subset</strong></div>
    </div>
    <div className="notice">
      <AlertTriangle size={18}/>
      <span>The final model was trained using the full feature dataset. Evaluation results above are historical measurements, not a fresh independent evaluation of the deployed model.</span>
    </div>
  </div>
  <Footer/>
</div>}
        {page === "Treatment & Monitoring" && <div className="content section-content treatment-page">
  <SectionHero
    kicker="FIELD REFERENCE"
    title="Treatment & monitoring"
    subtitle="Understand Apple Scab symptoms, explore responsible management practices, and maintain consistent orchard observations."
  />

  <div className="treatment-intro-grid">
    <div className="glass-panel treatment-intro-card">
      <span className="eyebrow">DISEASE IDENTIFICATION</span>
      <div className="treatment-card-icon"><Microscope size={22}/></div>
      <h2>Recognizing Apple Scab</h2>
      <p>Apple Scab is a fungal disease that can affect apple leaves and fruit. Leaf symptoms commonly include olive-green to dark, velvety spots.</p>
      <ul className="treatment-bullet-list">
        <li>Inspect both upper and lower leaf surfaces.</li>
        <li>Look for olive-green, brown or dark lesions.</li>
        <li>Check nearby leaves for similar symptoms.</li>
      </ul>
    </div>

    <div className="glass-panel treatment-intro-card">
      <span className="eyebrow">CONDITIONS TO WATCH</span>
      <div className="treatment-card-icon"><ThermometerSun size={22}/></div>
      <h2>Weather awareness</h2>
      <p>Wet foliage and suitable temperatures can favour infection. Prolonged leaf wetness is an important condition to monitor.</p>
      <ul className="treatment-bullet-list">
        <li>Record rainfall and irrigation.</li>
        <li>Observe prolonged leaf wetness.</li>
        <li>Note periods of humid or rainy weather.</li>
      </ul>
      <p className="treatment-muted">Live weather data is not currently connected to AgriScan.</p>
    </div>
  </div>

  <section className="treatment-section">
    <div className="treatment-section-heading">
      <span className="eyebrow">MANAGEMENT GUIDE</span>
      <h2>Responsible disease management</h2>
      <p>General educational practices for Apple Scab management. Actual decisions should follow local agricultural recommendations.</p>
    </div>

    <div className="treatment-management-grid">
      <article className="glass-panel treatment-management-card">
        <div className="treatment-card-icon"><Sprout size={22}/></div>
        <span className="treatment-step">01 · ORCHARD HYGIENE</span>
        <h3>Manage fallen leaves</h3>
        <p>Monitor fallen infected leaves and plant debris. Appropriate removal or decomposition practices can help reduce sources of fungal inoculum.</p>
      </article>

      <article className="glass-panel treatment-management-card">
        <div className="treatment-card-icon"><Droplets size={22}/></div>
        <span className="treatment-step">02 · MOISTURE MANAGEMENT</span>
        <h3>Reduce prolonged leaf wetness</h3>
        <p>Where practical, avoid unnecessary overhead irrigation and consider watering practices that allow foliage to dry more quickly.</p>
      </article>

      <article className="glass-panel treatment-management-card">
        <div className="treatment-card-icon"><Leaf size={22}/></div>
        <span className="treatment-step">03 · CANOPY MANAGEMENT</span>
        <h3>Maintain airflow</h3>
        <p>Appropriate pruning and canopy management can improve air circulation and help foliage dry. Follow local orchard management guidance.</p>
      </article>

      <article className="glass-panel treatment-management-card">
        <div className="treatment-card-icon"><ShieldCheck size={22}/></div>
        <span className="treatment-step">04 · EXPERT GUIDANCE</span>
        <h3>Confirm before treatment</h3>
        <p>Seek confirmation from an agricultural expert before selecting any fungicide. Follow approved product labels, timing and safety instructions.</p>
      </article>
    </div>
  </section>

  <section className="glass-panel treatment-monitor-panel">
    <div className="treatment-section-heading">
      <span className="eyebrow">FIELD MONITORING</span>
      <h2>Daily orchard inspection</h2>
      <p>Use this routine when inspecting apple trees. Record observations consistently so changes can be noticed over time.</p>
    </div>

    <div className="treatment-monitor-grid">
      <div className="treatment-monitor-step">
        <span>01</span>
        <div><h3>Inspect leaves</h3><p>Check upper and lower leaf surfaces for visible lesions.</p></div>
      </div>
      <div className="treatment-monitor-step">
        <span>02</span>
        <div><h3>Check nearby growth</h3><p>Inspect surrounding leaves and fruit for similar symptoms.</p></div>
      </div>
      <div className="treatment-monitor-step">
        <span>03</span>
        <div><h3>Record conditions</h3><p>Note rainfall, irrigation, leaf wetness and recent weather.</p></div>
      </div>
      <div className="treatment-monitor-step">
        <span>04</span>
        <div><h3>Track affected areas</h3><p>Record the tree or orchard block and seek confirmation when needed.</p></div>
      </div>
    </div>
  </section>

  <div className="glass-panel recent-panel treatment-checklist-panel">
    <div className="panel-heading">
      <div>
        <span className="eyebrow">INSPECTION CHECKLIST</span>
        <h2>Field inspection routine</h2>
        <p>Mark each task as you complete your inspection.</p>
      </div>
      <div className="treatment-card-icon"><CheckCircle2 size={22}/></div>
    </div>
    <Checklist/>
    <div className="notice"><ShieldCheck size={18}/> AgriScan provides preliminary image screening, not a confirmed diagnosis. Do not apply fungicides based solely on its prediction. Confirm disease and follow local agricultural expert guidance and product labels.</div>
  </div>

  <Footer/>
</div>}
        {page === "About AgriScan" && <div className="content section-content">
          <SectionHero kicker="PROJECT INFORMATION" title="About AgriScan" subtitle="A machine-learning academic prototype for preliminary apple leaf disease screening."/>
          <div className="glass-panel about-hero"><div className="about-mark"><Leaf size={40}/></div><div><span className="eyebrow">APPLE LEAF INTELLIGENCE</span><h2>Turning leaf images into useful screening signals.</h2><p>AgriScan explores handcrafted image features and supervised machine learning to classify apple leaf images into Healthy and Apple Scab categories.</p></div></div>
          <div className="about-grid"><InfoCard icon={Database} title="Dataset" text="PlantVillage subset: 1,645 Healthy images and 630 Apple Scab images, 2,275 images total."/><InfoCard icon={BrainCircuit} title="Model" text="Support Vector Machine with RBF kernel, C=10, class_weight balanced and probability estimates."/><InfoCard icon={Activity} title="Feature extraction" text="Six RGB statistics, six HSV statistics and four GLCM texture features."/><InfoCard icon={BookOpen} title="Technology" text="Python, Streamlit legacy interface, React, FastAPI, scikit-learn, Pillow, SQLite and Recharts." /></div>
          <div className="glass-panel recent-panel"><span className="eyebrow">CURRENT SCOPE & LIMITATIONS</span><h2>What AgriScan can and cannot do</h2><div className="scope-list"><p><CheckCircle2/> Classifies apple leaf images as Healthy or Apple Scab.</p><p><CheckCircle2/> Extracts 16 handcrafted colour and texture features.</p><p><AlertTriangle/> Does not diagnose other diseases or plant species.</p><p><AlertTriangle/> Does not estimate disease severity or segment lesions.</p><p><AlertTriangle/> Requires independent field validation before practical deployment.</p></div></div>
          <Footer/>
        </div>}
      </main>
    </div>
  );
}

function Metric({label,value,note,icon:Icon,color}) {
  return <div className="glass-panel metric-card"><div className={`metric-icon ${color}`}><Icon size={19}/></div><div className="metric-label">{label}</div><div className="metric-value">{value}</div><div className="metric-change"><small>{note}</small></div><div className={`metric-glow ${color}`}/></div>;
}
function SectionHero({kicker,title,subtitle}) {
  return <section className="section-hero"><div className="eyebrow"><span className="eyebrow-line"/>{kicker}</div><h1>{title}</h1><p>{subtitle}</p></section>;
}
function Empty({text}) { return <div className="empty-state"><Leaf size={25}/><span>{text}</span></div>; }
function Footer() { return <footer className="footer"><span>AgriScan <b>Â·</b> Apple Leaf Intelligence</span><span>Academic screening prototype Â· Not a definitive diagnosis</span></footer>; }
function QuickAction({icon:Icon,title,detail,onClick}) {
  return <button className="quick-action" onClick={onClick}><div className="quick-icon mint-bg"><Icon/></div><div><strong>{title}</strong><span>{detail}</span></div><ArrowUpRight size={17}/></button>;
}
function Probability({label,value}) {
  const v = Math.max(0,Math.min(100,Number(value)||0));
  return <div className="probability-row"><div><span>{label}</span><strong>{percent(v)}</strong></div><div className="prob-track"><i style={{width:`${v}%`,background:label==="Healthy"?"#72e6b0":"#f18d9a"}}/></div></div>;
}
function SpecimenThumb({record}) {
  const [failed, setFailed] = useState(false);
  if (!record.id || failed) return <div className="specimen-icon"><Leaf size={17}/></div>;
  return <div className="specimen-icon specimen-photo">
    <img className="specimen-thumb" src={`${API}/api/images/${record.id}`}
      alt={`${record.filename} leaf thumbnail`} loading="lazy"
      onError={() => setFailed(true)}/>
  </div>;
}

function BatchReport({ rows, onExport }) {
  const successful = rows.filter(row => row.ok);
  const failed = rows.filter(row => !row.ok);
  const healthy = successful.filter(row => row.prediction === "Healthy");
  const scab = successful.filter(row => row.prediction === "Apple Scab");
  const average = successful.length
    ? successful.reduce((sum, row) => sum + probability(row), 0) / successful.length
    : 0;

  function explanation(row) {
    if (row.prediction === "Healthy") {
      return {
        title: "Likely healthy",
        body: "The model classified this image as Healthy based on its extracted image features. This does not rule out every possible plant problem.",
        advice: "Continue routine monitoring and inspect other leaves for changes."
      };
    }
    return {
      title: "Possible Apple Scab",
      body: "The model classified this image as Apple Scab. This is a screening prediction, not a confirmed biological diagnosis.",
      advice: "Inspect both leaf surfaces and nearby leaves. Seek expert confirmation before choosing a treatment."
    };
  }

  function dateLabel(value) {
    if (!value || value === "Date unavailable") return "Date unavailable";
    const normalized = String(value).replace(" ", "T");
    const date = new Date(normalized);
    if (Number.isNaN(date.getTime())) return String(value);
    return date.toLocaleString("en-IN", {
      day: "2-digit", month: "short", year: "numeric",
      hour: "2-digit", minute: "2-digit"
    });
  }

  function confidenceLabel(value) {
    if (value >= 85) return "Higher model confidence";
    if (value >= 65) return "Moderate model confidence";
    return "Lower model confidence";
  }

  return (
    <section className="glass-panel recent-panel batch-report">
      <div className="panel-heading">
        <div>
          <span className="eyebrow">BATCH REPORT</span>
          <h2>Analysis results</h2>
          <p>{successful.length} successful Â· {failed.length} failed</p>
        </div>
        <button className="secondary-button" onClick={onExport}
          disabled={!successful.length}>
          Export complete CSV
        </button>
      </div>

      <div className="batch-summary-grid">
        <div className="batch-summary-card">
          <span>Images processed</span><strong>{successful.length}</strong>
        </div>
        <div className="batch-summary-card">
          <span>Healthy</span><strong>{healthy.length}</strong>
        </div>
        <div className="batch-summary-card">
          <span>Apple Scab</span><strong>{scab.length}</strong>
        </div>
        <div className="batch-summary-card">
          <span>Average confidence</span>
          <strong>{successful.length ? `${average.toFixed(1)}%` : "â€”"}</strong>
        </div>
      </div>

      <div className="batch-distribution">
        <div className="batch-distribution-heading">
          <strong>Classification distribution</strong>
          <span>{successful.length} successful scans</span>
        </div>
        <div className="batch-distribution-track">
          <i style={{width: `${successful.length ? healthy.length / successful.length * 100 : 0}%`}} />
        </div>
        <div className="batch-distribution-legend">
          <span>Healthy: {healthy.length}</span>
          <span>Apple Scab: {scab.length}</span>
        </div>
      </div>

      <div className="batch-detail-list">
        {rows.map((row, index) => {
          if (!row.ok) {
            return (
              <article className="batch-result-card batch-failed" key={row.id || index}>
                <div className="batch-result-top">
                  <strong>{row.filename}</strong>
                  <span className="status-pill scab">Failed</span>
                </div>
                <p>{row.error || "This image could not be processed."}</p>
              </article>
            );
          }

          const info = explanation(row);
          const confidence = probability(row);

          return (
            <details className="batch-result-card" key={row.id || index}>
              <summary>
                <span className="batch-result-name">
                  <strong>{row.filename}</strong>
                  <small>{dateLabel(row.created_at)}</small>
                </span>
                <span className={`status-pill ${row.prediction === "Healthy" ? "healthy" : "scab"}`}>
                  {row.prediction}
                </span>
                <strong className="confidence">{percent(confidence)}</strong>
                <span className="batch-expand-label">Details</span>
              </summary>
              <div className="batch-explanation">
                <h3>{info.title}</h3>
                <p>{info.body}</p>
                <div className="batch-confidence-note">
                  <strong>{confidenceLabel(confidence)}</strong>
                  <span>{percent(confidence)} model probability estimate. It is not a guarantee of diagnostic accuracy.</span>
                </div>
                <div className="batch-advice">
                  <strong>Recommended next step</strong>
                  <p>{info.advice}</p>
                </div>
              </div>
            </details>
          );
        })}
      </div>
      <p className="batch-report-disclaimer">
        AgriScan screens for Healthy and Apple Scab only. Model confidence is not a
        confirmed diagnosis. Consult a qualified agricultural expert before treatment.
      </p>
    </section>
  );
}

function RecordTable({rows}) {
  if (!rows.length) return <Empty text="No matching scan records. Run a diagnosis or adjust your search."/>;
  return <div className="table-wrap"><table><thead><tr><th>SPECIMEN</th><th>CLASSIFICATION</th><th>CONFIDENCE</th><th>SCANNED</th></tr></thead><tbody>{rows.map((r,i)=><tr key={r.id || i}><td><div className="specimen"><SpecimenThumb record={r}/><strong>{r.filename}</strong></div></td><td><span className={`status-pill ${r.prediction==="Healthy"?"healthy":"scab"}`}>{r.prediction}</span></td><td className="confidence">{percent(probability(r))}</td><td className="muted-cell">{r.created_at}</td></tr>)}</tbody></table></div>;
}
function InfoCard({icon:Icon,title,text}) {
  return <div className="glass-panel info-card"><div className="metric-icon mint"><Icon size={19}/></div><h3>{title}</h3><p>{text}</p></div>;
}
function Checklist() {
  const items = ["Inspect upper and lower leaf surfaces","Look for olive-brown or dark lesions","Check nearby leaves and fruit","Record the affected tree or orchard block","Seek expert confirmation when symptoms appear"];
  const [checked,setChecked] = useState([]);
  return <div className="checklist">{items.map((item,i)=><label key={item}><input type="checkbox" checked={checked.includes(i)} onChange={e=>setChecked(old=>e.target.checked?[...old,i]:old.filter(x=>x!==i))}/><span>{item}</span></label>)}<small>{checked.length} of {items.length} completed</small></div>;
}

export default App;
