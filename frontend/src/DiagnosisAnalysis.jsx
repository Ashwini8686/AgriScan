import React, { useEffect, useMemo, useState } from "react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis,
  CartesianGrid, Tooltip
} from "recharts";

const FEATURE_NAMES = [
  "R_mean", "R_std", "G_mean", "G_std", "B_mean", "B_std",
  "H_sin", "H_cos", "S_mean", "S_std", "V_mean", "V_std",
  "contrast", "homogeneity", "energy", "correlation"
];

const FEATURE_GROUPS = [
  ...Array(6).fill("RGB Colour"),
  ...Array(6).fill("HSV Colour"),
  ...Array(4).fill("GLCM Texture")
];

const FEATURE_INFO = [
  "Average red-channel intensity.",
  "Variation in red-channel intensity.",
  "Average green-channel intensity.",
  "Variation in green-channel intensity.",
  "Average blue-channel intensity.",
  "Variation in blue-channel intensity.",
  "Circular hue representation using sine.",
  "Circular hue representation using cosine.",
  "Average colour saturation.",
  "Variation in colour saturation.",
  "Average image brightness in HSV.",
  "Variation in image brightness.",
  "Measures local grayscale texture contrast.",
  "Measures local grayscale texture uniformity.",
  "Measures texture-pattern uniformity.",
  "Measures grayscale texture correlation."
];

const percent = value => `${Number(value || 0).toFixed(1)}%`;

function assessImage(url) {
  return new Promise(resolve => {
    const image = new Image();
    image.onload = () => {
      const canvas = document.createElement("canvas");
      const max = 512;
      const scale = Math.min(1, max / Math.max(image.width, image.height));
      canvas.width = Math.max(1, Math.round(image.width * scale));
      canvas.height = Math.max(1, Math.round(image.height * scale));

      const ctx = canvas.getContext("2d", { willReadFrequently: true });
      ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
      const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
      const gray = [];
      let red = 0, green = 0, blue = 0;
      const count = pixels.length / 4;

      for (let i = 0; i < pixels.length; i += 4) {
        red += pixels[i];
        green += pixels[i + 1];
        blue += pixels[i + 2];
        gray.push(
          0.299 * pixels[i] + 0.587 * pixels[i + 1] + 0.114 * pixels[i + 2]
        );
      }

      const brightness = (red + green + blue) / (3 * count);
      const diffs = [];
      for (let y = 0; y < canvas.height; y++) {
        for (let x = 0; x < canvas.width; x++) {
          const i = y * canvas.width + x;
          if (x + 1 < canvas.width) diffs.push(gray[i + 1] - gray[i]);
          if (y + 1 < canvas.height) diffs.push(gray[i + canvas.width] - gray[i]);
        }
      }

      const mean = diffs.reduce((a, b) => a + b, 0) / Math.max(1, diffs.length);
      const sharpness = diffs.reduce((a, b) => a + (b - mean) ** 2, 0) / Math.max(1, diffs.length);

      resolve({
        brightness,
        sharpness,
        width: image.naturalWidth,
        height: image.naturalHeight,
        brightnessStatus: brightness < 45 ? "Too dark" : brightness > 225 ? "Overexposed" : "Acceptable",
        sharpnessStatus: sharpness < 80 ? "Possibly blurry" : "Acceptable"
      });
    };
    image.onerror = () => resolve(null);
    image.src = url;
  });
}

function Metric({ label, value, status }) {
  return (
    <div className="analysis-metric">
      <span>{label}</span>
      <strong>{value}</strong>
      {status && <small>{status}</small>}
    </div>
  );
}

function AnalysisChart({ title, data }) {
  return (
    <div className="analysis-chart-card">
      <h4>{title}</h4>
      <div className="analysis-chart">
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#294638" />
            <XAxis dataKey="name" stroke="#a8c2b1" />
            <YAxis stroke="#a8c2b1" />
            <Tooltip
              contentStyle={{
                background: "#10271d",
                border: "1px solid #416b50",
                borderRadius: 10,
                color: "#fff"
              }}
            />
            <Bar dataKey="value" fill="#76bd8c" radius={[5, 5, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default function DiagnosisAnalysis({ result, imageUrl, fileName = "Uploaded image" }) {
  const [threshold, setThreshold] = useState(65);
  const [quality, setQuality] = useState(null);

  useEffect(() => {
    let active = true;
    setQuality(null);
    if (imageUrl) {
      assessImage(imageUrl).then(data => {
        if (active) setQuality(data);
      });
    }
    return () => { active = false; };
  }, [imageUrl]);

  const features = useMemo(() => {
    const raw = result?.features;
    if (!Array.isArray(raw)) return [];
    return (Array.isArray(raw[0]) ? raw[0] : raw).map(Number);
  }, [result]);

  if (!result) return null;

  const prediction = result.prediction;
  const score = Number(
    prediction === "Healthy"
      ? result.healthy_probability
      : result.scab_probability
  );
  const uncertain = score < threshold;

  const feature = index => Number(features[index] ?? 0);

  const rgbMeans = [
    { name: "Red", value: feature(0) },
    { name: "Green", value: feature(2) },
    { name: "Blue", value: feature(4) }
  ];

  const rgbVariation = [
    { name: "Red", value: feature(1) },
    { name: "Green", value: feature(3) },
    { name: "Blue", value: feature(5) }
  ];

  const hsvData = [
    { name: "Saturation", value: feature(8) },
    { name: "Brightness", value: feature(10) }
  ];

  const textureData = [
    { name: "Contrast", value: feature(12) },
    { name: "Homogeneity", value: feature(13) },
    { name: "Energy", value: feature(14) },
    { name: "Correlation", value: feature(15) }
  ];

  return (
    <div className="diagnosis-analysis">
      <section className="analysis-section">
        <div className="analysis-heading">
          <div>
            <span className="analysis-kicker">MODEL ASSESSMENT</span>
            <h2>Diagnosis assessment</h2>
            <p>Review the model prediction and its confidence estimate.</p>
          </div>
          <span className={`analysis-status ${uncertain ? "uncertain" : prediction === "Healthy" ? "healthy" : "diseased"}`}>
            {uncertain ? "Uncertain result" : prediction === "Healthy" ? "Likely Healthy" : "Likely Apple Scab"}
          </span>
        </div>

        <div className="threshold-control">
          <div>
            <strong>Confidence threshold</strong>
            <span>Adjust the minimum confidence required for a likely-result label.</span>
          </div>
          <strong>{threshold}%</strong>
          <input
            type="range"
            min="50"
            max="95"
            step="5"
            value={threshold}
            onChange={event => setThreshold(Number(event.target.value))}
          />
        </div>

        <div className="analysis-probabilities">
          <div>
            <div className="analysis-probability-label"><span>Healthy</span><strong>{percent(result.healthy_probability)}</strong></div>
            <div className="analysis-track"><span style={{ width: `${Math.max(0, Math.min(100, Number(result.healthy_probability)))}%` }} /></div>
          </div>
          <div>
            <div className="analysis-probability-label"><span>Apple Scab</span><strong>{percent(result.scab_probability)}</strong></div>
            <div className="analysis-track"><span style={{ width: `${Math.max(0, Math.min(100, Number(result.scab_probability)))}%` }} /></div>
          </div>
        </div>

        <div className="analysis-notice">
          {uncertain
            ? "Uncertain result. Retake the photograph under clear lighting and seek verification."
            : prediction === "Apple Scab"
              ? "The model classified this image as Apple Scab. Inspect the leaf for olive-brown or dark lesions."
              : "The model classified this image as Healthy. Continue monitoring the plant for changes."}
        </div>

        <p className="analysis-disclaimer">
          These are SVM probability estimates, not calibrated field probabilities.
          A score below 100% does not necessarily indicate disease presence. It represents
          the model's estimated score for the alternative class.
        </p>
      </section>

      <section className="analysis-section">
        <div className="analysis-heading">
          <div>
            <span className="analysis-kicker">IMAGE INSPECTION</span>
            <h2>Image quality assessment</h2>
            <p>Basic image checks before interpreting the extracted features.</p>
          </div>
        </div>
        {quality ? (
          <div className="analysis-metrics-grid">
            <Metric label="Brightness" value={quality.brightness.toFixed(2)} status={quality.brightnessStatus} />
            <Metric label="Sharpness" value={quality.sharpness.toFixed(2)} status={quality.sharpnessStatus} />
            <Metric label="Image dimensions" value={`${quality.width} × ${quality.height}`} />
            <Metric label="Image file" value={fileName} />
          </div>
        ) : (
          <p className="analysis-muted">Image quality assessment unavailable.</p>
        )}
      </section>

      <section className="analysis-section">
        <div className="analysis-heading">
          <div>
            <span className="analysis-kicker">FEATURE VISUALIZATION</span>
            <h2>Colour analysis</h2>
            <p>Image-level colour measurements extracted from the leaf photograph.</p>
          </div>
        </div>
        <div className="analysis-charts-grid">
          <AnalysisChart title="RGB channel means" data={rgbMeans} />
          <AnalysisChart title="RGB channel variation" data={rgbVariation} />
          <AnalysisChart title="HSV characteristics" data={hsvData} />
        </div>
        <p className="analysis-disclaimer">
          RGB and HSV values are image-level measurements. They do not independently identify disease.
        </p>
      </section>

      <section className="analysis-section">
        <div className="analysis-heading">
          <div>
            <span className="analysis-kicker">TEXTURE ANALYSIS</span>
            <h2>GLCM texture feature distribution</h2>
            <p>Grayscale texture measurements extracted from the image.</p>
          </div>
        </div>
        <AnalysisChart title="GLCM texture features" data={textureData} />
      </section>

      <section className="analysis-section">
        <div className="analysis-heading">
          <div>
            <span className="analysis-kicker">MODEL INPUT</span>
            <h2>Complete feature extraction report</h2>
            <p>{features.length} numerical features extracted from the uploaded image.</p>
          </div>
        </div>
        <div className="feature-table-wrap">
          <table className="analysis-feature-table">
            <thead>
              <tr><th>Feature</th><th>Category</th><th>Value</th><th>Explanation</th></tr>
            </thead>
            <tbody>
              {FEATURE_NAMES.map((name, index) => (
                <tr key={name}>
                  <td>{name}</td>
                  <td>{FEATURE_GROUPS[index]}</td>
                  <td>{features[index] === undefined ? "—" : features[index].toFixed(6)}</td>
                  <td>{FEATURE_INFO[index]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="analysis-section">
        <div className="analysis-heading">
          <div>
            <span className="analysis-kicker">DECISION PROCESS</span>
            <h2>How AgriScan reached its prediction</h2>
          </div>
        </div>
        <div className="analysis-explanation">
          <p>
            AgriScan extracted {features.length} numerical features from "{fileName}".
            These features represent the image's colour distribution and grayscale texture patterns.
          </p>
          <p>
            The extracted feature vector was passed to the trained Support Vector Machine
            (SVM) classifier using an RBF kernel. The classifier produced the final class
            prediction and probability estimates.
          </p>
          <strong>Final model prediction: {prediction}</strong>
          <p className="analysis-disclaimer">
            This is an automated screening result, not a confirmed plant disease diagnosis.
          </p>
        </div>
      </section>
    </div>
  );
}
