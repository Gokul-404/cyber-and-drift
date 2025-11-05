import { useState, useEffect } from 'react';
import { apiService } from '../services/api';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import Toast from '../components/Toast';

const DriftMonitoring = () => {
  const [driftStatus, setDriftStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [modelName, setModelName] = useState('');
  const [referenceFile, setReferenceFile] = useState(null);
  const [currentFile, setCurrentFile] = useState(null);
  const [checkingDrift, setCheckingDrift] = useState(false);
  const [driftResults, setDriftResults] = useState(null);
  const [toast, setToast] = useState(null);

  useEffect(() => {
    fetchDriftStatus();
  }, []);

  const fetchDriftStatus = async () => {
    try {
      const response = await apiService.drift.status();
      setDriftStatus(response.data);
    } catch (error) {
      console.error('Error fetching drift status:', error);
      setToast({ message: 'Error fetching drift status', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const handleCheckDrift = async () => {
    if (!modelName.trim()) {
      setToast({ message: 'Please enter a model name', type: 'warning' });
      return;
    }
    
    if (!referenceFile || !currentFile) {
      setToast({ message: 'Please select both reference and current data files', type: 'warning' });
      return;
    }

    setCheckingDrift(true);
    
    try {
      const response = await apiService.drift.check(modelName, referenceFile, currentFile);
      
      if (response.data.error) {
        setToast({ message: `Drift check failed: ${response.data.error}`, type: 'error' });
      } else {
        setDriftResults(response.data);
        setToast({ message: 'Drift check completed successfully!', type: 'success' });
      }
    } catch (error) {
      console.error('Error checking drift:', error);
      setToast({ message: 'Error checking drift: ' + (error.response?.data?.detail || error.message), type: 'error' });
    } finally {
      setCheckingDrift(false);
    }
  };

  const mockDriftData = [
    { timestamp: '10:00', score: 0.1 },
    { timestamp: '11:00', score: 0.15 },
    { timestamp: '12:00', score: 0.2 },
    { timestamp: '13:00', score: 0.25 },
    { timestamp: '14:00', score: 0.22 },
    { timestamp: '15:00', score: 0.18 },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-panel p-6 rounded-lg">
        <h1 className="text-3xl font-bold mb-2">
          <span className="text-neon-blue">📊 Drift</span>
          <span className="text-neon-pink"> Monitoring</span>
        </h1>
        <p className="text-gray-400">
          Monitor data, concept, and prediction drift across all models
        </p>
      </div>

      {/* Drift Status Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-panel p-6 rounded-lg border border-neon-blue/30">
          <h3 className="text-lg font-semibold mb-2 text-neon-blue">Total Models</h3>
          <p className="text-3xl font-bold">{driftStatus?.total_models || 0}</p>
        </div>
        <div className="glass-panel p-6 rounded-lg border border-neon-pink/30">
          <h3 className="text-lg font-semibold mb-2 text-neon-pink">Models with Drift</h3>
          <p className="text-3xl font-bold">{driftStatus?.models_with_drift || 0}</p>
        </div>
        <div className="glass-panel p-6 rounded-lg border border-neon-green/30">
          <h3 className="text-lg font-semibold mb-2 text-neon-green">Healthy Models</h3>
          <p className="text-3xl font-bold">{driftStatus?.models_healthy || 0}</p>
        </div>
      </div>

      {/* Drift Chart */}
      <div className="glass-panel p-6 rounded-lg">
        <h2 className="text-xl font-bold mb-4 text-neon-blue">Drift Score Over Time</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={mockDriftData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#ffffff15" />
            <XAxis dataKey="timestamp" stroke="#00f3ff" />
            <YAxis stroke="#00f3ff" />
            <Tooltip 
              contentStyle={{ background: '#0a0e27', border: '1px solid #00f3ff' }}
              labelStyle={{ color: '#00f3ff' }}
            />
            <Line type="monotone" dataKey="score" stroke="#ff006e" strokeWidth={2} dot={{ fill: '#ff006e' }} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Drift Results */}
      {driftResults && (
        <div className="glass-panel p-6 rounded-lg border border-neon-purple/30">
          <h2 className="text-xl font-bold mb-4 text-neon-purple">Drift Detection Results</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 bg-neon-blue/10 rounded-lg">
              <p className="text-sm text-gray-400">Model Name</p>
              <p className="text-xl font-bold">{driftResults.model_name}</p>
            </div>
            <div className="p-4 bg-neon-pink/10 rounded-lg">
              <p className="text-sm text-gray-400">Drift Detected</p>
              <p className={`text-xl font-bold ${driftResults.drift_detected ? 'text-neon-pink' : 'text-neon-green'}`}>
                {driftResults.drift_detected ? 'YES' : 'NO'}
              </p>
            </div>
            <div className="p-4 bg-neon-green/10 rounded-lg">
              <p className="text-sm text-gray-400">Drift Score</p>
              <p className="text-xl font-bold">{driftResults.drift_score}</p>
            </div>
            <div className="p-4 bg-neon-purple/10 rounded-lg">
              <p className="text-sm text-gray-400">Method</p>
              <p className="text-xl font-bold">{driftResults.method}</p>
            </div>
          </div>
          <div className="mt-4 p-4 bg-gray-800/50 rounded-lg">
            <p className="text-sm text-gray-400">Recommendation</p>
            <p className="text-neon-blue">{driftResults.recommendation}</p>
          </div>
        </div>
      )}

      {/* Upload Section */}
      <div className="glass-panel p-6 rounded-lg">
        <h2 className="text-xl font-bold mb-4 text-neon-pink">Check Drift</h2>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Model Name</label>
            <input
              type="text"
              value={modelName}
              onChange={(e) => setModelName(e.target.value)}
              className="w-full p-3 rounded-lg bg-gray-900/50 border border-neon-blue/30 
                       focus:border-neon-blue focus:outline-none text-white"
              placeholder="my-model"
            />
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium mb-2">Reference Data (CSV)</label>
              <input
                type="file"
                accept=".csv"
                onChange={(e) => setReferenceFile(e.target.files[0])}
                className="w-full p-3 rounded-lg bg-gray-900/50 border border-neon-blue/30 text-white"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-2">Current Data (CSV)</label>
              <input
                type="file"
                accept=".csv"
                onChange={(e) => setCurrentFile(e.target.files[0])}
                className="w-full p-3 rounded-lg bg-gray-900/50 border border-neon-blue/30 text-white"
              />
            </div>
          </div>
          <button 
            onClick={handleCheckDrift}
            disabled={checkingDrift}
            className="w-full p-3 rounded-lg bg-gradient-to-r from-neon-blue to-neon-purple
                     hover:shadow-lg hover:shadow-neon-blue/50 transition-all duration-200
                     disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {checkingDrift ? (
              <span className="flex items-center justify-center">
                <span className="animate-spin mr-2">🔍</span>
                Checking Drift...
              </span>
            ) : 'Run Drift Check'}
          </button>
        </div>
      </div>

      {/* Toast Notification */}
      {toast && (
        <Toast 
          message={toast.message} 
          type={toast.type} 
          onClose={() => setToast(null)} 
        />
      )}
    </div>
  );
};

export default DriftMonitoring;