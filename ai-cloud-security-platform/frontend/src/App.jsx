import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import CyberpunkBackground from './components/CyberpunkBackground/CyberpunkBackground';
import Navbar from './components/Shared/Navbar';
import Dashboard from './pages/Dashboard';
import DriftMonitoring from './pages/DriftMonitoring';
import ThreatDetection from './pages/ThreatDetection';
import CTIRAIntegration from './pages/CTIRAIntegration';
import ModelManagement from './pages/ModelManagement';

function App() {
  return (
    <Router>
      <div className="relative min-h-screen">
        <CyberpunkBackground />
        
        <div className="relative z-10">
          <Navbar />
          
          <main className="container mx-auto px-4 py-8">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/drift" element={<DriftMonitoring />} />
              <Route path="/threats" element={<ThreatDetection />} />
              <Route path="/ctira" element={<CTIRAIntegration />} />
              <Route path="/models" element={<ModelManagement />} />
            </Routes>
          </main>
        </div>
        
        {/* Scanline effect */}
        <div className="scanline fixed inset-0 pointer-events-none z-50" />
      </div>
    </Router>
  );
}

export default App;
