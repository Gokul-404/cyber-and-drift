import { useState, useEffect } from 'react';
import { apiService } from '../services/api';

const ModelManagement = () => {
  const [models, setModels] = useState([]);
  const [trainingJobs, setTrainingJobs] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [training, setTraining] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [modelName, setModelName] = useState('');
  const [description, setDescription] = useState('');
  const [trainingData, setTrainingData] = useState(null);
  const [trainingModelName, setTrainingModelName] = useState('');

  useEffect(() => {
    fetchModels();
    fetchTrainingJobs();
  }, []);

  const fetchModels = async () => {
    try {
      const response = await apiService.models.getAll();
      setModels(response.data.models || []);
    } catch (error) {
      console.error('Error fetching models:', error);
    }
  };

  const fetchTrainingJobs = async () => {
    try {
      const response = await apiService.models.getTrainingJobs();
      setTrainingJobs(response.data.jobs || []);
    } catch (error) {
      console.error('Error fetching training jobs:', error);
    }
  };

  const handleFileUpload = (event) => {
    setSelectedFile(event.target.files[0]);
  };

  const handleTrainingDataUpload = (event) => {
    setTrainingData(event.target.files[0]);
  };

  const uploadModel = async () => {
    if (!selectedFile || !modelName) {
      alert('Please select a file and enter a model name');
      return;
    }

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('model_file', selectedFile);
      formData.append('model_name', modelName);
      formData.append('description', description);

      const response = await apiService.models.upload(formData);
      
      if (response.data.success) {
        alert(`Model uploaded successfully! Model ID: ${response.data.model_id}`);
        setModelName('');
        setDescription('');
        setSelectedFile(null);
        fetchModels();
      } else {
        alert('Upload failed: ' + response.data.message);
      }
    } catch (error) {
      console.error('Upload error:', error);
      alert('Upload failed: ' + error.message);
    } finally {
      setUploading(false);
    }
  };

  const trainModel = async () => {
    if (!trainingData || !trainingModelName) {
      alert('Please select training data and enter a model name');
      return;
    }

    setTraining(true);
    try {
      const formData = new FormData();
      formData.append('training_data', trainingData);
      formData.append('model_name', trainingModelName);
      formData.append('training_config', JSON.stringify({}));

      const response = await apiService.models.train(formData);
      
      if (response.data.success) {
        alert(`Training started! Job ID: ${response.data.job_id}`);
        setTrainingModelName('');
        setTrainingData(null);
        fetchTrainingJobs();
      } else {
        alert('Training failed: ' + response.data.message);
      }
    } catch (error) {
      console.error('Training error:', error);
      alert('Training failed: ' + error.message);
    } finally {
      setTraining(false);
    }
  };

  const checkDrift = async (modelId) => {
    try {
      const response = await apiService.models.checkDrift(modelId);
      
      if (response.data.success) {
        if (response.data.drift_detected) {
          alert(`Drift detected! Score: ${(response.data.drift_score * 100).toFixed(1)}%. ${response.data.message}`);
          if (response.data.retraining_triggered) {
            fetchTrainingJobs();
          }
        } else {
          alert(`No significant drift detected. Score: ${(response.data.drift_score * 100).toFixed(1)}%`);
        }
      } else {
        alert('Drift check failed: ' + response.data.message);
      }
    } catch (error) {
      console.error('Drift check error:', error);
      alert('Drift check failed: ' + error.message);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'uploaded': return 'text-green-400';
      case 'trained': return 'text-blue-400';
      case 'retrained': return 'text-purple-400';
      case 'training': return 'text-yellow-400';
      case 'retraining': return 'text-orange-400';
      case 'failed': return 'text-red-400';
      default: return 'text-gray-400';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-panel p-6 rounded-lg">
        <h1 className="text-4xl font-bold mb-2">
          <span className="text-neon-blue neon-glow-blue">Model</span>
          <span className="text-neon-pink neon-glow-pink"> Management</span>
        </h1>
        <p className="text-gray-400">
          Upload, train, and monitor your AI models with automatic drift detection
        </p>
      </div>

      {/* Upload Section */}
      <div className="glass-panel p-6 rounded-lg">
        <h2 className="text-2xl font-bold mb-4 text-neon-blue">
          📤 Upload Model
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Model File (.pkl, .h5, .pt, .onnx)
            </label>
            <input
              type="file"
              accept=".pkl,.h5,.pt,.onnx,.joblib"
              onChange={handleFileUpload}
              className="w-full p-3 rounded-lg bg-gray-800 border border-gray-600 text-white"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Model Name
            </label>
            <input
              type="text"
              value={modelName}
              onChange={(e) => setModelName(e.target.value)}
              placeholder="Enter model name"
              className="w-full p-3 rounded-lg bg-gray-800 border border-gray-600 text-white"
            />
          </div>
        </div>
        <div className="mt-4">
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Description (Optional)
          </label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe your model..."
            rows={3}
            className="w-full p-3 rounded-lg bg-gray-800 border border-gray-600 text-white"
          />
        </div>
        <button
          onClick={uploadModel}
          disabled={uploading || !selectedFile || !modelName}
          className="mt-4 px-6 py-3 bg-gradient-to-r from-neon-blue to-neon-purple 
                     text-white rounded-lg font-semibold hover:shadow-lg 
                     hover:shadow-neon-blue/50 transition-all duration-200
                     disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {uploading ? 'Uploading...' : 'Upload Model'}
        </button>
      </div>

      {/* Training Section */}
      <div className="glass-panel p-6 rounded-lg">
        <h2 className="text-2xl font-bold mb-4 text-neon-pink">
          🎯 Train New Model
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Training Data (CSV)
            </label>
            <input
              type="file"
              accept=".csv"
              onChange={handleTrainingDataUpload}
              className="w-full p-3 rounded-lg bg-gray-800 border border-gray-600 text-white"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Model Name
            </label>
            <input
              type="text"
              value={trainingModelName}
              onChange={(e) => setTrainingModelName(e.target.value)}
              placeholder="Enter model name"
              className="w-full p-3 rounded-lg bg-gray-800 border border-gray-600 text-white"
            />
          </div>
        </div>
        <button
          onClick={trainModel}
          disabled={training || !trainingData || !trainingModelName}
          className="mt-4 px-6 py-3 bg-gradient-to-r from-neon-pink to-neon-purple 
                     text-white rounded-lg font-semibold hover:shadow-lg 
                     hover:shadow-neon-pink/50 transition-all duration-200
                     disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {training ? 'Training...' : 'Start Training'}
        </button>
      </div>

      {/* Models List */}
      <div className="glass-panel p-6 rounded-lg">
        <h2 className="text-2xl font-bold mb-4 text-neon-green">
          🤖 Your Models
        </h2>
        {models.length === 0 ? (
          <p className="text-gray-400">No models uploaded yet.</p>
        ) : (
          <div className="space-y-4">
            {models.map((model) => (
              <div key={model.model_id} className="p-4 rounded-lg bg-gray-800 border border-gray-600">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="text-lg font-semibold text-white">{model.model_name}</h3>
                    <p className="text-sm text-gray-400">ID: {model.model_id}</p>
                    <p className="text-sm text-gray-400">Version: {model.version}</p>
                    {model.description && (
                      <p className="text-sm text-gray-300 mt-1">{model.description}</p>
                    )}
                  </div>
                  <div className="text-right">
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(model.status)}`}>
                      {model.status}
                    </span>
                    <div className="mt-2 space-x-2">
                      <button
                        onClick={() => checkDrift(model.model_id)}
                        className="px-3 py-1 bg-neon-blue text-white rounded text-sm hover:bg-neon-blue/80"
                      >
                        Check Drift
                      </button>
                    </div>
                  </div>
                </div>
                <div className="mt-3 flex space-x-4 text-sm text-gray-400">
                  <span>Format: {model.format}</span>
                  <span>Size: {(model.file_size / 1024).toFixed(1)} KB</span>
                  <span>Monitoring: {model.drift_monitoring ? '✅' : '❌'}</span>
                  <span>Auto-retrain: {model.auto_retrain ? '✅' : '❌'}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Training Jobs */}
      <div className="glass-panel p-6 rounded-lg">
        <h2 className="text-2xl font-bold mb-4 text-neon-purple">
          ⚙️ Training Jobs
        </h2>
        {trainingJobs.length === 0 ? (
          <p className="text-gray-400">No training jobs yet.</p>
        ) : (
          <div className="space-y-4">
            {trainingJobs.map((job) => (
              <div key={job.job_id} className="p-4 rounded-lg bg-gray-800 border border-gray-600">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="text-lg font-semibold text-white">{job.model_name}</h3>
                    <p className="text-sm text-gray-400">Job ID: {job.job_id}</p>
                    <p className="text-sm text-gray-400">
                      Started: {new Date(job.started_at).toLocaleString()}
                    </p>
                  </div>
                  <div className="text-right">
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(job.status)}`}>
                      {job.status}
                    </span>
                    {job.progress !== undefined && (
                      <div className="mt-2">
                        <div className="w-32 bg-gray-700 rounded-full h-2">
                          <div 
                            className="bg-neon-blue h-2 rounded-full transition-all duration-300"
                            style={{ width: `${job.progress}%` }}
                          ></div>
                        </div>
                        <span className="text-xs text-gray-400">{job.progress}%</span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ModelManagement;




