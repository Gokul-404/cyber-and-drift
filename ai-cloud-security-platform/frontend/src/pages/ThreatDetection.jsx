import { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { apiService } from '../services/api';
import { showThreatAlert, showCloudAlert, initNotificationSystem, playAlertSound } from '../utils/notifications';
import Toast from '../components/Toast';

const ThreatDetection = () => {
  const [urlInput, setUrlInput] = useState('');
  const [scanning, setScanning] = useState(false);
  const [scanResults, setScanResults] = useState(null);
  const [preventionLog, setPreventionLog] = useState([]);
  
  // Cloud scanning state
  const [selectedPlatform, setSelectedPlatform] = useState('aws');
  const [cloudScanning, setCloudScanning] = useState(false);
  const [cloudResults, setCloudResults] = useState(null);
  
  // Alert state
  const [alerts, setAlerts] = useState([]);
  const [showAlertPanel, setShowAlertPanel] = useState(true);
  
  // Recent scans history
  const [scanHistory, setScanHistory] = useState([]);
  
  // Progress indicator
  const [scanProgress, setScanProgress] = useState(0);
  
  // Toast notification state
  const [toast, setToast] = useState(null);

  // Initialize notification system and load scan history
  useEffect(() => {
    initNotificationSystem();
    
    // Load scan history from localStorage
    const savedHistory = localStorage.getItem('scanHistory');
    if (savedHistory) {
      setScanHistory(JSON.parse(savedHistory));
    }
  }, []);
  
  // Save scan history to localStorage whenever it changes
  useEffect(() => {
    if (scanHistory.length > 0) {
      localStorage.setItem('scanHistory', JSON.stringify(scanHistory));
    }
  }, [scanHistory]);

  const mockThreats = [
    { id: 1, severity: 'CRITICAL', source: '192.168.1.100', description: 'SQL injection attempt detected', time: '2 min ago' },
    { id: 2, severity: 'HIGH', source: '10.0.0.50', description: 'Brute force attack on SSH', time: '15 min ago' },
    { id: 3, severity: 'MEDIUM', source: '172.16.0.20', description: 'Unusual API access pattern', time: '1 hour ago' },
  ];

  const getSeverityColor = (severity) => {
    const colors = {
      CRITICAL: 'bg-neon-pink/20 border-neon-pink text-neon-pink',
      HIGH: 'bg-orange-500/20 border-orange-500 text-orange-500',
      MEDIUM: 'bg-yellow-500/20 border-yellow-500 text-yellow-500',
      LOW: 'bg-neon-blue/20 border-neon-blue text-neon-blue'
    };
    return colors[severity] || colors.LOW;
  };

  const scanWebsite = async () => {
    if (!urlInput.trim()) {
      showToast('Please enter a URL to scan', 'warning');
      return;
    }

    setScanning(true);
    setScanProgress(0);
    
    // Simulate progress
    const progressInterval = setInterval(() => {
      setScanProgress(prev => Math.min(prev + 20, 90));
    }, 300);
    
    try {
      const response = await apiService.threats.scanWebsite(urlInput, false);
      if (response.data.success) {
        const results = response.data.scan_results;
        setScanProgress(100);
        clearInterval(progressInterval);
        setScanResults(results);
        
        // Add to scan history
        const historyEntry = {
          id: Date.now(),
          url: urlInput,
          domain: results.domain,
          severity: results.severity,
          threatScore: results.threat_score,
          timestamp: new Date().toISOString(),
          type: 'website'
        };
        setScanHistory(prev => [historyEntry, ...prev].slice(0, 10)); // Keep last 10
        
        // Show toast instead of alert
        showToast(`Scan complete! Severity: ${results.severity}`, 
                  results.safe ? 'success' : 'warning');
        
        // Show real-time alert if threats found
        if (!results.safe && (results.severity === 'CRITICAL' || results.severity === 'HIGH')) {
          showThreatAlert({
            severity: results.severity,
            description: `${results.threat_score} threat indicators found in ${results.domain}`,
            url: results.url
          });
          
          addAlert({
            type: 'threat',
            severity: results.severity,
            message: `Threat detected: ${results.url}`,
            timestamp: new Date().toISOString()
          });
        }
      } else {
        showToast('Scan failed. Please check the URL and try again.', 'error');
      }
    } catch (error) {
      console.error('Website scan error:', error);
      showToast('Error scanning website. Make sure the backend is running.', 'error');
      clearInterval(progressInterval);
    } finally {
      setScanning(false);
      setTimeout(() => setScanProgress(0), 1000);
    }
  };

  const blockUrl = () => {
    if (!scanResults) return;
    const action = {
      id: Date.now(),
      action: '🚫 URL Blocked',
      target: scanResults.url,
      time: new Date().toLocaleTimeString()
    };
    setPreventionLog([action, ...preventionLog]);
    showToast(`URL blocked: ${scanResults.url}`, 'success');
  };

  const addToBlacklist = () => {
    if (!scanResults) return;
    const action = {
      id: Date.now(),
      action: '📋 Added to Blacklist',
      target: scanResults.domain,
      time: new Date().toLocaleTimeString()
    };
    setPreventionLog([action, ...preventionLog]);
    showToast(`Domain added to blacklist: ${scanResults.domain}`, 'success');
  };

  const alertTeam = () => {
    if (!scanResults) return;
    const action = {
      id: Date.now(),
      action: '🚨 SOC Alert Sent',
      target: 'Security Team',
      time: new Date().toLocaleTimeString()
    };
    setPreventionLog([action, ...preventionLog]);
    showToast('Security team has been notified!', 'success');
  };

  // Cloud platform scanning
  const scanCloud = async () => {
    setCloudScanning(true);
    try {
      const response = await apiService.threats.scanCloud(selectedPlatform, true);
      if (response.data.success) {
        const results = response.data.scan_results;
        setCloudResults(results);
        
        showToast(`${selectedPlatform.toUpperCase()} scan complete! Compliance: ${results.compliance_score}/100`, 
                  results.compliance_score >= 80 ? 'success' : 'warning');
        
        // Show alerts for critical/high findings
        const criticalFindings = results.findings.filter(f => 
          f.severity === 'CRITICAL' || f.severity === 'HIGH'
        );
        
        if (criticalFindings.length > 0) {
          playAlertSound('CRITICAL');
          criticalFindings.forEach(finding => {
            showCloudAlert(finding);
          });
          
          addAlert({
            type: 'cloud',
            severity: results.severity,
            message: `${criticalFindings.length} critical issues found in ${results.platform}`,
            timestamp: new Date().toISOString()
          });
        }
      } else {
        showToast('Cloud scan failed. Please try again.', 'error');
      }
    } catch (error) {
      console.error('Cloud scan error:', error);
      showToast('Error scanning cloud platform. Make sure the backend is running.', 'error');
    } finally {
      setCloudScanning(false);
    }
  };

  const remediateFinding = (finding) => {
    const action = {
      id: Date.now(),
      action: '🔧 Remediation Applied',
      target: finding.resource,
      time: new Date().toLocaleTimeString()
    };
    setPreventionLog([action, ...preventionLog]);
    addAlert({
      type: 'remediation',
      severity: 'INFO',
      message: `Remediation applied for ${finding.resource}`,
      timestamp: new Date().toISOString()
    });
    showToast(`Remediation initiated for: ${finding.resource}`, 'success');
  };

  // Add alert to alert panel
  const addAlert = (alert) => {
    setAlerts(prev => [{ id: Date.now(), ...alert }, ...prev].slice(0, 10)); // Keep last 10
  };

  const clearAlerts = () => {
    setAlerts([]);
  };
  
  // Toast notification helper
  const showToast = (message, type = 'info') => {
    setToast({ message, type });
  };
  
  // Export scan report
  const exportReport = () => {
    if (!scanResults) {
      showToast('No scan results to export', 'warning');
      return;
    }
    
    const report = {
      scan_date: new Date().toISOString(),
      url: scanResults.url,
      domain: scanResults.domain,
      severity: scanResults.severity,
      threat_score: scanResults.threat_score,
      confidence: scanResults.confidence,
      safe: scanResults.safe,
      threats_found: scanResults.threats_found,
      threat_categories: scanResults.threat_categories,
      recommendations: scanResults.recommendations,
      security_indicators: scanResults.security_indicators
    };
    
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `threat-report-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
    
    showToast('Report exported successfully!', 'success');
    
    addAlert({
      type: 'remediation',
      severity: 'INFO',
      message: 'Scan report exported successfully',
      timestamp: new Date().toISOString()
    });
  };
  
  // Quick scan presets
  const quickScanPresets = [
    { label: '🚨 Malicious', url: 'http://malicious-phishing-site.example.com' },
    { label: '✅ Safe', url: 'https://www.google.com' },
    { label: '⚠️ Suspicious', url: 'http://192.168.1.1/admin' },
  ];
  
  const quickScan = (url) => {
    setUrlInput(url);
    setTimeout(() => {
      if (url) scanWebsite();
    }, 100);
  };
  
  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyPress = (e) => {
      if (e.ctrlKey || e.metaKey) {
        switch(e.key) {
          case 'Enter':
            if (urlInput) {
              scanWebsite();
              e.preventDefault();
            }
            break;
          case 'k':
            setUrlInput('');
            e.preventDefault();
            break;
          case 'e':
            exportReport();
            e.preventDefault();
            break;
        }
      }
    };
    
    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [urlInput, scanResults]);

  // Prepare chart data
  const getThreatDistributionData = () => {
    if (!scanResults || !scanResults.threat_categories) return [];
    
    const categoryMap = {
      'phishing': { name: 'Phishing', value: 1, color: '#FF1493' },
      'malware': { name: 'Malware', value: 1, color: '#FF4500' },
      'ssl_issues': { name: 'SSL Issues', value: 1, color: '#FFD700' },
      'suspicious_redirect': { name: 'Redirects', value: 1, color: '#FF6347' },
      'domain_issues': { name: 'Domain Issues', value: 1, color: '#FFA500' },
      'unknown': { name: 'Unknown', value: 1, color: '#00CED1' }
    };

    return scanResults.threat_categories.map(cat => 
      categoryMap[cat] || { name: cat, value: 1, color: '#00CED1' }
    );
  };

  const getThreatScoreData = () => {
    if (!scanResults) return [];
    return [
      { name: 'Threat Score', value: scanResults.threat_score, fill: '#FF1493' },
      { name: 'Safe Score', value: 100 - scanResults.threat_score, fill: '#00FF88' }
    ];
  };

  const COLORS = ['#FF1493', '#FF4500', '#FFD700', '#FF6347', '#FFA500', '#00CED1'];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-panel p-6 rounded-lg data-stream">
        <h1 className="text-3xl font-bold mb-2">
          <span className="text-neon-blue">🛡️ Threat</span>
          <span className="text-neon-pink"> Detection</span>
        </h1>
        <p className="text-gray-400">
          Real-time security threats and automated website scanning
        </p>
      </div>

      {/* Website Scanner */}
      <div className="glass-panel p-6 rounded-lg border border-neon-blue/30 circuit-path">
        <h2 className="text-xl font-bold mb-4 text-neon-blue">🌐 Website Threat Scanner</h2>
        <p className="text-gray-400 mb-4">Scan any website for malware, phishing, SSL issues, and security threats</p>
        
        {/* Quick Scan Presets */}
        <div className="flex items-center space-x-2 mb-4">
          <p className="text-sm text-gray-400">Quick Scan:</p>
          {quickScanPresets.map((preset) => (
            <button
              key={preset.url}
              onClick={() => quickScan(preset.url)}
              className="px-3 py-1 bg-gray-800 hover:bg-gray-700 border border-gray-600 rounded text-xs transition-all interactive-card"
            >
              {preset.label}
            </button>
          ))}
        </div>
        
        <div className="flex space-x-4 mb-4">
          <input
            type="text"
            value={urlInput}
            onChange={(e) => setUrlInput(e.target.value)}
            placeholder="Enter website URL (e.g., https://example.com)"
            className="flex-1 px-4 py-3 bg-gray-900/50 border border-gray-700 rounded-lg text-white focus:border-neon-blue focus:outline-none"
            onKeyPress={(e) => e.key === 'Enter' && scanWebsite()}
          />
          <button
            onClick={scanWebsite}
            disabled={scanning}
            className="px-8 py-3 bg-neon-blue/20 hover:bg-neon-blue/30 border border-neon-blue text-neon-blue rounded-lg font-bold transition-all disabled:opacity-50 interactive-card"
          >
            {scanning ? (
              <span className="flex items-center">
                <span className="animate-spin mr-2">🔍</span>
                Scanning...
              </span>
            ) : '🔍 Scan Website'}
          </button>
        </div>
        
        {/* Progress Bar */}
        {scanning && scanProgress > 0 && (
          <div className="mb-4">
            <div className="w-full bg-gray-700 rounded-full h-2 mb-2">
              <div 
                className="bg-neon-blue h-2 rounded-full transition-all duration-300"
                style={{ width: `${scanProgress}%` }}
              />
            </div>
            <p className="text-center text-sm text-gray-400">{scanProgress}% Complete - Analyzing patterns...</p>
          </div>
        )}
        
        {/* Keyboard Shortcuts Hint */}
        <p className="text-xs text-gray-500 mb-4">
          💡 Shortcuts: Ctrl+Enter to scan, Ctrl+K to clear, Ctrl+E to export report
        </p>

        {/* Scan Results */}
        {scanResults && (
          <div className="space-y-6 mt-6">
            {/* Severity Banner */}
            <div className={`p-6 rounded-lg border-2 ${
              scanResults.severity === 'CRITICAL' ? 'bg-neon-pink/20 border-neon-pink' :
              scanResults.severity === 'HIGH' ? 'bg-orange-500/20 border-orange-500' :
              scanResults.severity === 'MEDIUM' ? 'bg-yellow-500/20 border-yellow-500' :
              'bg-neon-green/20 border-neon-green'
            } data-stream`}>
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-2xl font-bold mb-2">
                    {scanResults.safe ? '✅ Website is Safe' : '⚠️ Threats Detected'}
                  </h3>
                  <p className="text-lg">Severity: <span className="font-bold">{scanResults.severity}</span></p>
                  <p className="text-sm mt-1">Confidence: {(scanResults.confidence * 100).toFixed(0)}% | Threat Score: {scanResults.threat_score}/100</p>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-400">Scanned URL:</p>
                  <p className="font-mono text-sm">{scanResults.url}</p>
                  <p className="text-xs text-gray-500 mt-1">{new Date(scanResults.scanned_at).toLocaleString()}</p>
                </div>
              </div>
            </div>

            {/* Threat Categories & Indicators */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Categories */}
              <div className="glass-panel p-4 rounded-lg circuit-path">
                <h4 className="text-lg font-bold mb-3 text-neon-pink">🎯 Threat Categories</h4>
                <div className="flex flex-wrap gap-2">
                  {scanResults.threat_categories.map((cat, idx) => (
                    <span key={idx} className="px-3 py-1 bg-neon-pink/20 border border-neon-pink/50 rounded-full text-sm interactive-card">
                      {cat.replace('_', ' ').toUpperCase()}
                    </span>
                  ))}
                </div>
              </div>

              {/* Indicators */}
              <div className="glass-panel p-4 rounded-lg circuit-path">
                <h4 className="text-lg font-bold mb-3 text-neon-blue">🔍 Security Indicators</h4>
                <div className="space-y-1">
                  {scanResults.indicators && scanResults.indicators.length > 0 ? (
                    scanResults.indicators.map((ind, idx) => (
                      <p key={idx} className="text-sm text-gray-300">• {ind}</p>
                    ))
                  ) : (
                    <p className="text-sm text-gray-500">No specific indicators</p>
                  )}
                </div>
              </div>
            </div>

            {/* Threats Found */}
            {scanResults.threats_found && scanResults.threats_found.length > 0 && (
              <div className="glass-panel p-6 rounded-lg border border-orange-500/30 circuit-path">
                <h4 className="text-xl font-bold mb-4 text-orange-500">⚠️ Threats Detected ({scanResults.threats_found.length})</h4>
                <div className="space-y-2">
                  {scanResults.threats_found.map((threat, idx) => (
                    <div key={idx} className="p-3 bg-orange-500/10 rounded border border-orange-500/30 interactive-card">
                      <p className="text-white">• {threat}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Charts */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Threat Distribution Pie Chart */}
              {getThreatDistributionData().length > 0 && (
                <div className="glass-panel p-6 rounded-lg circuit-path">
                  <h4 className="text-lg font-bold mb-4 text-neon-pink">📊 Threat Distribution</h4>
                  <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                      <Pie
                        data={getThreatDistributionData()}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {getThreatDistributionData().map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}

              {/* Threat Score Bar Chart */}
              <div className="glass-panel p-6 rounded-lg circuit-path">
                <h4 className="text-lg font-bold mb-4 text-neon-blue">📈 Threat vs Safe Score</h4>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={getThreatScoreData()}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                    <XAxis dataKey="name" stroke="#888" />
                    <YAxis stroke="#888" />
                    <Tooltip contentStyle={{ backgroundColor: '#1a1a2e', border: '1px solid #333' }} />
                    <Legend />
                    <Bar dataKey="value" fill="#00CED1" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Recommendations */}
            <div className="glass-panel p-6 rounded-lg border border-neon-green/30 circuit-path">
              <h4 className="text-xl font-bold mb-4 text-neon-green">💡 Security Recommendations</h4>
              <div className="space-y-2">
                {scanResults.recommendations.map((rec, idx) => (
                  <div key={idx} className="p-3 bg-neon-green/10 rounded border border-neon-green/30 interactive-card">
                    <p className="text-white">{idx + 1}. {rec}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Prevention Actions */}
            <div className="glass-panel p-6 rounded-lg border border-neon-pink/30 circuit-path">
              <div className="flex items-center justify-between mb-4">
                <h4 className="text-xl font-bold text-neon-pink">⚡ Automated Prevention Actions</h4>
                <button
                  onClick={exportReport}
                  className="px-4 py-2 bg-neon-green/20 hover:bg-neon-green/30 border border-neon-green text-neon-green rounded-lg font-bold transition-all interactive-card"
                >
                  📥 Export Report
                </button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <button
                  onClick={blockUrl}
                  className="px-6 py-4 bg-neon-pink/20 hover:bg-neon-pink/30 border border-neon-pink rounded-lg font-bold transition-all interactive-card"
                >
                  🚫 Block URL
                </button>
                <button
                  onClick={addToBlacklist}
                  className="px-6 py-4 bg-orange-500/20 hover:bg-orange-500/30 border border-orange-500 rounded-lg font-bold transition-all interactive-card"
                >
                  📋 Add to Blacklist
                </button>
                <button
                  onClick={alertTeam}
                  className="px-6 py-4 bg-neon-blue/20 hover:bg-neon-blue/30 border border-neon-blue rounded-lg font-bold transition-all interactive-card"
                >
                  🚨 Alert SOC Team
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Cloud Platform Scanner */}
      <div className="glass-panel p-6 rounded-lg border border-neon-pink/30 circuit-path">
        <h2 className="text-xl font-bold mb-4 text-neon-pink">🌩️ Cloud Platform Security Scanner</h2>
        <p className="text-gray-400 mb-4">Scan AWS, Azure, or GCP for security misconfigurations and compliance issues</p>
        
        <div className="flex space-x-4 mb-6">
          <select
            value={selectedPlatform}
            onChange={(e) => setSelectedPlatform(e.target.value)}
            className="px-4 py-3 bg-gray-900/50 border border-gray-700 rounded-lg text-white focus:border-neon-pink focus:outline-none"
          >
            <option value="aws">🟠 AWS (Amazon Web Services)</option>
            <option value="azure">🔵 Azure (Microsoft)</option>
            <option value="gcp">🌐 GCP (Google Cloud)</option>
          </select>
          <button
            onClick={scanCloud}
            disabled={cloudScanning}
            className="px-8 py-3 bg-neon-pink/20 hover:bg-neon-pink/30 border border-neon-pink text-neon-pink rounded-lg font-bold transition-all disabled:opacity-50 flex-shrink-0 interactive-card"
          >
            {cloudScanning ? (
              <span className="flex items-center">
                <span className="animate-spin mr-2">🔍</span>
                Scanning...
              </span>
            ) : '🔍 Scan Cloud'}
          </button>
        </div>

        {/* Cloud Scan Results */}
        {cloudResults && (
          <div className="space-y-6 mt-6">
            {/* Compliance Score Banner */}
            <div className={`p-6 rounded-lg border-2 ${
              cloudResults.severity === 'CRITICAL' ? 'bg-neon-pink/20 border-neon-pink' :
              cloudResults.severity === 'HIGH' ? 'bg-orange-500/20 border-orange-500' :
              cloudResults.severity === 'MEDIUM' ? 'bg-yellow-500/20 border-yellow-500' :
              'bg-neon-green/20 border-neon-green'
            } data-stream`}>
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-2xl font-bold mb-2">
                    {cloudResults.compliance_score >= 80 ? '✅ Good Security Posture' : '⚠️ Security Issues Found'}
                  </h3>
                  <p className="text-lg">Compliance Score: <span className="font-bold">{cloudResults.compliance_score}/100</span></p>
                  <p className="text-sm mt-1">Severity: {cloudResults.severity} | Total Findings: {cloudResults.total_findings}</p>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-400">Platform:</p>
                  <p className="text-2xl font-bold">{cloudResults.platform}</p>
                  <p className="text-xs text-gray-500 mt-1">{new Date(cloudResults.scanned_at).toLocaleString()}</p>
                </div>
              </div>
            </div>

            {/* Findings Breakdown */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="glass-panel p-4 rounded-lg border border-neon-pink/30 circuit-path">
                <p className="text-sm text-gray-400">Critical</p>
                <p className="text-3xl font-bold text-neon-pink">{cloudResults.findings_breakdown.critical}</p>
              </div>
              <div className="glass-panel p-4 rounded-lg border border-orange-500/30 circuit-path">
                <p className="text-sm text-gray-400">High</p>
                <p className="text-3xl font-bold text-orange-500">{cloudResults.findings_breakdown.high}</p>
              </div>
              <div className="glass-panel p-4 rounded-lg border border-yellow-500/30 circuit-path">
                <p className="text-sm text-gray-400">Medium</p>
                <p className="text-3xl font-bold text-yellow-500">{cloudResults.findings_breakdown.medium}</p>
              </div>
              <div className="glass-panel p-4 rounded-lg border border-neon-blue/30 circuit-path">
                <p className="text-sm text-gray-400">Low</p>
                <p className="text-3xl font-bold text-neon-blue">{cloudResults.findings_breakdown.low}</p>
              </div>
            </div>

            {/* Resources Scanned */}
            <div className="glass-panel p-6 rounded-lg circuit-path">
              <h4 className="text-lg font-bold mb-3 text-neon-blue">📁 Resources Scanned</h4>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {Object.entries(cloudResults.resources_scanned).map(([resource, count]) => (
                  <div key={resource} className="p-2 bg-gray-800/50 rounded interactive-card">
                    <p className="text-sm text-gray-400">{resource}</p>
                    <p className="text-xl font-bold">{count}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Security Findings */}
            <div className="glass-panel p-6 rounded-lg border border-orange-500/30 circuit-path">
              <h4 className="text-xl font-bold mb-4 text-orange-500">⚠️ Security Findings</h4>
              <div className="space-y-3">
                {cloudResults.findings.map((finding) => (
                  <div key={finding.id} className={`p-4 rounded-lg border ${
                    finding.severity === 'CRITICAL' ? 'bg-neon-pink/10 border-neon-pink/30' :
                    finding.severity === 'HIGH' ? 'bg-orange-500/10 border-orange-500/30' :
                    finding.severity === 'MEDIUM' ? 'bg-yellow-500/10 border-yellow-500/30' :
                    'bg-neon-blue/10 border-neon-blue/30'
                  } interactive-card`}>
                    <div className="flex justify-between items-start mb-2">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-1">
                          <span className={`px-2 py-1 rounded text-xs font-bold ${
                            finding.severity === 'CRITICAL' ? 'bg-neon-pink/20 text-neon-pink' :
                            finding.severity === 'HIGH' ? 'bg-orange-500/20 text-orange-500' :
                            finding.severity === 'MEDIUM' ? 'bg-yellow-500/20 text-yellow-500' :
                            'bg-neon-blue/20 text-neon-blue'
                          }`}>
                            {finding.severity}
                          </span>
                          <span className="text-sm text-gray-500 font-mono">{finding.id}</span>
                        </div>
                        <h5 className="font-bold text-lg">{finding.issue}</h5>
                        <p className="text-sm text-gray-400 mt-1">Resource: <span className="font-mono">{finding.resource}</span></p>
                        <p className="text-sm mt-2">{finding.description}</p>
                        <div className="mt-3 p-2 bg-neon-green/10 rounded border border-neon-green/30">
                          <p className="text-sm text-neon-green">💡 Remediation: {finding.remediation}</p>
                        </div>
                      </div>
                      <button
                        onClick={() => remediateFinding(finding)}
                        className="ml-4 px-4 py-2 bg-neon-green/20 hover:bg-neon-green/30 border border-neon-green text-neon-green rounded text-sm font-bold interactive-card"
                      >
                        🔧 Fix
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Recommendations */}
            <div className="glass-panel p-6 rounded-lg border border-neon-green/30 circuit-path">
              <h4 className="text-xl font-bold mb-4 text-neon-green">💡 Security Recommendations</h4>
              <div className="space-y-2">
                {cloudResults.recommendations.map((rec, idx) => (
                  <div key={idx} className="p-3 bg-neon-green/10 rounded border border-neon-green/30 interactive-card">
                    <p className="text-white">{idx + 1}. {rec}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Prevention Log */}
      {preventionLog.length > 0 && (
        <div className="glass-panel p-6 rounded-lg circuit-path">
          <h2 className="text-xl font-bold mb-4 text-neon-green">📜 Prevention Action Log</h2>
          <div className="space-y-2">
            {preventionLog.map((log) => (
              <div key={log.id} className="p-3 bg-neon-green/10 rounded border border-neon-green/30 flex justify-between items-center interactive-card">
                <div>
                  <span className="font-bold">{log.action}</span>
                  <span className="text-gray-400 ml-3">→ {log.target}</span>
                </div>
                <span className="text-sm text-gray-500">{log.time}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recent Scans History */}
      {scanHistory.length > 0 && (
        <div className="glass-panel p-6 rounded-lg border border-neon-purple/30 circuit-path">
          <h2 className="text-xl font-bold mb-4 text-neon-purple">📊 Recent Scans History</h2>
          <div className="space-y-3">
            {scanHistory.map((scan) => (
              <div key={scan.id} className="p-4 bg-gray-800/50 rounded-lg flex justify-between items-center hover:bg-gray-800/70 transition-all interactive-card">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-1">
                    <span className={`px-2 py-1 rounded text-xs font-bold ${
                      scan.severity === 'CRITICAL' ? 'bg-neon-pink/20 text-neon-pink' :
                      scan.severity === 'HIGH' ? 'bg-orange-500/20 text-orange-500' :
                      scan.severity === 'MEDIUM' ? 'bg-yellow-500/20 text-yellow-500' :
                      'bg-neon-green/20 text-neon-green'
                    }`}>
                      {scan.severity}
                    </span>
                    <span className="text-sm text-gray-400">{scan.type === 'website' ? '🌐 Website' : '☁️ Cloud'}</span>
                  </div>
                  <p className="font-mono text-sm text-white truncate">{scan.url || scan.domain}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    Threat Score: {scan.threatScore}/100 | {new Date(scan.timestamp).toLocaleString()}
                  </p>
                </div>
                <button
                  onClick={() => {
                    setUrlInput(scan.url || '');
                    if (scan.type === 'website') {
                      setTimeout(scanWebsite, 100);
                    }
                  }}
                  className="ml-4 px-3 py-1 bg-neon-blue/20 hover:bg-neon-blue/30 border border-neon-blue text-neon-blue rounded text-sm interactive-card"
                >
                  🔄 Rescan
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Threat Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="glass-panel p-4 rounded-lg border border-neon-pink/30 circuit-path">
          <p className="text-sm text-gray-400">Critical</p>
          <p className="text-3xl font-bold text-neon-pink">1</p>
        </div>
        <div className="glass-panel p-4 rounded-lg border border-orange-500/30 circuit-path">
          <p className="text-sm text-gray-400">High</p>
          <p className="text-3xl font-bold text-orange-500">1</p>
        </div>
        <div className="glass-panel p-4 rounded-lg border border-yellow-500/30 circuit-path">
          <p className="text-sm text-gray-400">Medium</p>
          <p className="text-3xl font-bold text-yellow-500">1</p>
        </div>
        <div className="glass-panel p-4 rounded-lg border border-neon-green/30 circuit-path">
          <p className="text-sm text-gray-400">Mitigated</p>
          <p className="text-3xl font-bold text-neon-green">45</p>
        </div>
      </div>

      {/* Active Threats */}
      <div className="glass-panel p-6 rounded-lg circuit-path">
        <h2 className="text-xl font-bold mb-4 text-neon-blue">⚠️ Active Threats</h2>
        <div className="space-y-3">
          {mockThreats.map((threat) => (
            <div
              key={threat.id}
              className={`p-4 rounded-lg border ${getSeverityColor(threat.severity)} interactive-card`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <span className="font-bold">{threat.severity}</span>
                    <span className="text-sm text-gray-400">from {threat.source}</span>
                  </div>
                  <p className="text-white mb-2">{threat.description}</p>
                  <p className="text-xs text-gray-500">{threat.time}</p>
                </div>
                <div className="flex space-x-2">
                  <button className="px-3 py-1 rounded bg-neon-blue/20 hover:bg-neon-blue/30 text-neon-blue text-sm interactive-card">
                    Details
                  </button>
                  <button className="px-3 py-1 rounded bg-neon-green/20 hover:bg-neon-green/30 text-neon-green text-sm interactive-card">
                    Mitigate
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Real-time Alert Panel */}
      {showAlertPanel && alerts.length > 0 && (
        <div className="fixed top-20 right-6 w-96 z-50 space-y-2">
          <div className="glass-panel p-4 rounded-lg border border-neon-pink/50 data-stream">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-lg font-bold text-neon-pink flex items-center">
                <span className="animate-pulse mr-2">🔔</span>
                Real-time Alerts
              </h3>
              <div className="flex space-x-2">
                <button
                  onClick={clearAlerts}
                  className="text-xs text-gray-400 hover:text-white"
                >
                  Clear All
                </button>
                <button
                  onClick={() => setShowAlertPanel(false)}
                  className="text-gray-400 hover:text-white"
                >
                  ✕
                </button>
              </div>
            </div>
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {alerts.map((alert) => (
                <div
                  key={alert.id}
                  className={`p-3 rounded-lg border ${
                    alert.severity === 'CRITICAL' ? 'bg-neon-pink/20 border-neon-pink' :
                    alert.severity === 'HIGH' ? 'bg-orange-500/20 border-orange-500' :
                    alert.severity === 'INFO' ? 'bg-neon-blue/20 border-neon-blue' :
                    'bg-yellow-500/20 border-yellow-500'
                  } animate-slideIn interactive-card`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <p className="font-bold text-sm mb-1">
                        {alert.type === 'threat' ? '⚠️ Threat' :
                         alert.type === 'cloud' ? '☁️ Cloud' : '🔧 Action'}
                      </p>
                      <p className="text-xs">{alert.message}</p>
                    </div>
                    <span className="text-xs text-gray-500">
                      {new Date(alert.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Toggle Alert Panel Button */}
      {!showAlertPanel && alerts.length > 0 && (
        <button
          onClick={() => setShowAlertPanel(true)}
          className="fixed top-20 right-6 z-50 px-4 py-2 bg-neon-pink/20 border border-neon-pink rounded-lg text-neon-pink font-bold animate-pulse interactive-card"
        >
          🔔 {alerts.length} Alerts
        </button>
      )}

      {/* Automated Prevention Stats */}
      <div className="glass-panel p-6 rounded-lg circuit-path">
        <h2 className="text-xl font-bold mb-4 text-neon-pink">⚡ Automated Prevention</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="p-4 rounded-lg bg-neon-blue/10 border border-neon-blue/30 circuit-path">
            <h3 className="font-bold mb-2">🚫 IPs Blocked</h3>
            <p className="text-3xl font-bold">23</p>
            <p className="text-sm text-gray-400 mt-1">Last 24 hours</p>
          </div>
          <div className="p-4 rounded-lg bg-neon-green/10 border border-neon-green/30 circuit-path">
            <h3 className="font-bold mb-2">✅ Auto-Responses</h3>
            <p className="text-3xl font-bold">156</p>
            <p className="text-sm text-gray-400 mt-1">Actions taken</p>
          </div>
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

export default ThreatDetection;