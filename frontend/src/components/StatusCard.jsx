import { useEffect, useState, useRef } from "react";
import axios from "axios";
import { Shield, AlertTriangle, Smartphone, Coffee, Moon } from "lucide-react";

export default function StatusCard({ mode = "live", externalStatus = null }) {
  const [status, setStatus] = useState({ state: "safe", message: "System Off", voice: "" });
  const [isError, setIsError] = useState(false);
  const [lastState, setLastState] = useState("");
  const [isActive, setIsActive] = useState(false);
  const speechRef = useRef(null);

  const speak = (text, forceSpeak = false) => {
    if (!text || (text === lastState && !forceSpeak)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9;
    utterance.pitch = 1.1;
    window.speechSynthesis.speak(utterance);
  };

  useEffect(() => {
    if (mode === "upload" && externalStatus) {
      setStatus(externalStatus);
      const alertStates = ["sleepy", "mobile", "drinking"];
      const isAlert = alertStates.includes(externalStatus.state);
      setIsError(isAlert);
      
      // Force speak for upload mode since it's a one-shot analysis
      if (externalStatus.state !== "safe" && externalStatus.state !== "error") {
        speak(externalStatus.voice, true);
        setLastState(externalStatus.state);
      } else {
        if (externalStatus.state === "safe") speak("Driver is safely driving", true);
        setLastState("safe");
      }
    }
  }, [externalStatus, mode]);

  useEffect(() => {
    if (!isActive || mode !== "live") {
      if (mode === "live") window.speechSynthesis.cancel();
      return;
    }

    const interval = setInterval(() => {
      axios.get("http://127.0.0.1:8000/status")
        .then(res => {
          const { state, message, voice } = res.data;
          setStatus({ state, message, voice });
          
          const alertStates = ["sleepy", "mobile", "drinking"];
          const isAlert = alertStates.includes(state);
          setIsError(isAlert);

          if (state !== lastState) {
             speak(voice);
             setLastState(state);
          }
        })
        .catch(() => {
          setStatus({ state: "error", message: "Connection Lost ⚠️", voice: "System disconnected" });
          setIsError(true);
        });
    }, 1000);

    return () => {
      clearInterval(interval);
      window.speechSynthesis.cancel();
    };
  }, [isActive, lastState, mode]);

  const getStatusColor = () => {
    if (!isActive && mode === "live") return "#64748b";
    if (status.state === "safe") return "#10b981";
    if (status.state === "sleepy") return "#ef4444";
    if (["mobile", "drinking"].includes(status.state)) return "#f59e0b";
    return "#ef4444";
  };

  const getAlertIcon = () => {
    if (status.state === "mobile") return <Smartphone size={64} />;
    if (status.state === "drinking") return <Coffee size={64} />;
    if (status.state === "sleepy") return <Moon size={64} />;
    return <AlertTriangle size={64} />;
  };

  return (
    <div className={`glass-card status-card ${isError ? "status-error alert-pulse-border" : "status-safe"}`} 
         style={{ borderColor: getStatusColor() }}>
      <div className="status-header">
        <span className="status-title">{mode === "live" ? "DRIVER SAFETY GUARD V2" : "MANUAL IMAGE ANALYSIS"}</span>
        {mode === "live" && (
          <button 
            className={`arm-button ${isActive ? "armed" : "disarmed"}`}
            onClick={() => {
              setIsActive(!isActive);
              if (!isActive) {
                const u = new SpeechSynthesisUtterance("System Armed. Safety monitoring active.");
                window.speechSynthesis.speak(u);
              }
            }}
          >
            {isActive ? "DISARM" : "ARM SYSTEM"}
          </button>
        )}
      </div>

      <div className="status-body">
        <div className="icon-wrapper" style={{ color: getStatusColor() }}>
          {status.state !== "safe" && (isActive || mode === "upload") ? (
            <div className="alert-pulse">{getAlertIcon()}</div>
          ) : (
            <Shield className={(isActive || mode === "upload") ? "" : "dimmed"} size={64} />
          )}
        </div>
        
        <h2 className="status-text" style={{ color: getStatusColor() }}>
          {!isActive && mode === "live" ? "System Standby" : status.message}
        </h2>
        
        <p className="status-message">
          {(isActive || mode === "upload") && status.voice ? `Voice: "${status.voice}"` : "Click ARM to begin real-time behavior analysis"}
        </p>

        {isError && (isActive || mode === "upload") && (
          <div className="danger-zone">
            IMMEDIATE ACTION REQUIRED
          </div>
        )}
      </div>
    </div>
  );
}
