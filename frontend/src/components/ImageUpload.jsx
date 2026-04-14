import { useState, useRef } from "react";
import axios from "axios";
import { Upload } from "lucide-react";

export default function ImageUpload({ onStatusUpdate }) {
  const [imagePreview, setImagePreview] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const fileInputRef = useRef(null);

  const handleImageChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Show preview
    const reader = new FileReader();
    reader.onload = () => {
      setImagePreview(reader.result);
    };
    reader.readAsDataURL(file);

    // Send to backend
    const formData = new FormData();
    formData.append("file", file);

    setIsAnalyzing(true);
    onStatusUpdate({ state: "safe", message: "Analyzing...", voice: "" });
    try {
      const res = await axios.post("http://127.0.0.1:8000/analyze-image", formData, {
        headers: {
          "Content-Type": "multipart/form-data"
        }
      });
      onStatusUpdate(res.data);
      if (res.data.image_base64) {
        setImagePreview(`data:image/jpeg;base64,${res.data.image_base64}`);
      }
    } catch (err) {
      console.error(err);
      onStatusUpdate({ state: "error", message: "Error analyzing image", voice: "Analysis failed" });
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="upload-container" style={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', position: 'relative' }}>
      {imagePreview ? (
        <img src={imagePreview} alt="Uploaded" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      ) : (
        <div className="upload-placeholder" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', color: '#94a3b8', gap: '1rem' }}>
          <Upload size={64} opacity={0.5} />
          <h2>Upload driver image for manual safety check</h2>
        </div>
      )}
      
      <div style={{ position: 'absolute', bottom: '20px' }}>
        <input 
          type="file" 
          accept="image/*" 
          onChange={handleImageChange} 
          ref={fileInputRef} 
          style={{ display: 'none' }} 
        />
        <button 
          className="arm-button disarmed" 
          style={{ padding: '1rem 2rem', fontSize: '1.2rem', boxShadow: '0 0 20px rgba(59, 130, 246, 0.5)' }}
          onClick={() => fileInputRef.current.click()}
          disabled={isAnalyzing}
        >
          {isAnalyzing ? "Analyzing Frame..." : "Select Image from PC"}
        </button>
      </div>
    </div>
  );
}
