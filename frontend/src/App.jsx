import { useState } from "react";
import VideoStream from "./components/VideoStream";
import StatusCard from "./components/StatusCard";
import ImageUpload from "./components/ImageUpload";

function App() {
  const [mode, setMode] = useState("live"); // 'live' or 'upload'
  const [uploadStatus, setUploadStatus] = useState(null);

  return (
    <div className="app-container">
      <header className="glass-header">
        <div className="logo">
          <span className="icon">🚗</span>
          <h1>Driver Safety <span className="highlight">AI PRO</span></h1>
        </div>
        <div className="system-status">
          <span className="pulse-dot"></span>
          {mode === "live" ? "Live Monitoring" : "Manual Analysis"}
        </div>
      </header>

      <div className="mode-controls" style={{ display: 'flex', gap: '1rem', marginBottom: '2rem', justifyContent: 'center' }}>
        <button 
          className={`arm-button ${mode === "live" ? "disarmed" : ""}`}
          style={{ padding: '0.75rem 1.5rem', fontSize: '1rem', border: mode !== "live" ? '1px solid #333' : 'none' }}
          onClick={() => setMode("live")}
        >
          📡 Live Camera
        </button>
        <button 
          className={`arm-button ${mode === "upload" ? "disarmed" : ""}`}
          style={{ padding: '0.75rem 1.5rem', fontSize: '1rem', border: mode !== "upload" ? '1px solid #333' : 'none' }}
          onClick={() => setMode("upload")}
        >
          🖼️ Manually Add Images
        </button>
      </div>

      <main className="main-content">
        <div className="video-section">
          {mode === "live" ? <VideoStream /> : <ImageUpload onStatusUpdate={setUploadStatus} />}
          <div className="hud-overlay">
            <div className="hud-corner top-left"></div>
            <div className="hud-corner top-right"></div>
            <div className="hud-corner bottom-left"></div>
            <div className="hud-corner bottom-right"></div>
            {mode === "live" && <div className="scanning-line"></div>}
          </div>
        </div>
        
        <aside className="sidebar">
          <StatusCard mode={mode} externalStatus={uploadStatus} />
          <div className="analytics-preview glass-card">
            <h3>System Info</h3>
            <div className="info-grid">
              <div className="info-item">
                <span className="label">Engine</span>
                <span className="value">{mode === "live" ? "YOLOv8s + Cam" : "Static AI Analysis"}</span>
              </div>
              <div className="info-item">
                <span className="label">Inference</span>
                <span className="value">{mode === "live" ? "Real-time" : "On-Demand"}</span>
              </div>
            </div>
          </div>
        </aside>
      </main>

      <footer className="footer">
        Powered by Advanced Computer Vision
      </footer>
    </div>
  );
}

export default App;
