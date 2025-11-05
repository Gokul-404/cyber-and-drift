import { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { apiService } from '../services/api';
import Toast from '../components/Toast';

const CTIRAIntegration = () => {
  const [ctiraHealth, setCtiraHealth] = useState(null);
  const [threatInput, setThreatInput] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [driftMetrics, setDriftMetrics] = useState(null);
  const [toast, setToast] = useState(null);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);

  useEffect(() => {
    fetchCtiraHealth();
    fetchDriftMetrics();
  }, []);

  const fetchCtiraHealth = async () => {
    try {
      const response = await apiService.ctira.health();
      setCtiraHealth(response.data);
    } catch (error) {
      console.error('Error fetching CTIRA health:', error);
    }
  };

  const fetchDriftMetrics = async () => {
    try {
      const response = await apiService.ctira.drift();
      setDriftMetrics(response.data.drift_metrics);
    } catch (error) {
      console.error('Error fetching drift metrics:', error);
    }
  };

  const showToast = (message, type = 'info') => {
    setToast({ message, type });
  };

  const analyzeThreat = async () => {
    if (!threatInput.trim()) {
      showToast('Please enter a threat description', 'warning');
      return;
    }
    
    setLoading(true);
    try {
      // Use enhanced analysis endpoint
      const response = await fetch('http://localhost:8002/api/v1/analyze/enhanced', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          threat_description: threatInput
        })
      });

      if (!response.ok) throw new Error('Analysis failed');

      const data = await response.json();
      setAnalysis(data);
      showToast('✅ Enhanced threat analysis complete!', 'success');
    } catch (error) {
      console.error('Error analyzing threat:', error);
      showToast('❌ Analysis failed. Is CTIRA running on port 8002?', 'error');
    } finally {
      setLoading(false);
    }
  };

  const sendChatMessage = async () => {
    if (!chatInput.trim()) return;

    const userMessage = {
      role: 'user',
      content: chatInput,
      timestamp: new Date().toLocaleTimeString()
    };

    setChatMessages(prev => [...prev, userMessage]);
    setChatLoading(true);

    try {
      const response = await fetch('http://localhost:8002/api/v1/chat/cybersecurity', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: chatInput
        })
      });

      if (!response.ok) throw new Error('Chat failed');

      const data = await response.json();

      const botMessage = {
        role: 'assistant',
        content: data.answer,
        code_example: data.code_example,
        resources: data.resources,
        timestamp: new Date().toLocaleTimeString()
      };

      setChatMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        role: 'assistant',
        content: '❌ Failed to get response. Please ensure CTIRA is running on port 8002.',
        timestamp: new Date().toLocaleTimeString()
      };
      setChatMessages(prev => [...prev, errorMessage]);
    } finally {
      setChatLoading(false);
      setChatInput('');
    }
  };

  // Chart data preparation
  const getMitreChartData = () => {
    if (!analysis?.mitre_techniques) return [];
    
    const tacticCounts = {};
    analysis.mitre_techniques.forEach(tech => {
      const tactics = tech.tactic.split(', ');
      tactics.forEach(tactic => {
        tacticCounts[tactic] = (tacticCounts[tactic] || 0) + 1;
      });
    });

    return Object.entries(tacticCounts).map(([name, value]) => ({
      name: name.length > 15 ? name.substring(0, 15) + '...' : name,
      fullName: name,
      value
    }));
  };

  const getAttackChainData = () => {
    if (!analysis?.attack_chain) return [];
    
    return analysis.attack_chain.map((chain, idx) => ({
      phase: `Phase ${chain.phase}`,
      tactic: chain.tactic,
      technique: chain.technique,
      progress: ((idx + 1) / analysis.attack_chain.length) * 100
    }));
  };

  const quickExamples = [
    {
      label: '🔥 APT Attack',
      desc: 'Advanced Persistent Threat (APT29/Cozy Bear) detected using stolen credentials to access cloud infrastructure with signs of data exfiltration'
    },
    {
      label: '💥 Log4Shell',
      desc: 'Log4Shell (CVE-2021-44228) remote code execution vulnerability detected in Java applications with active exploitation attempts'
    },
    {
      label: '🦠 Ransomware',
      desc: 'Ransomware detected encrypting critical business files and demanding Bitcoin payment with Cobalt Strike beacon communication'
    },
    {
      label: '🔒 SQL Injection',
      desc: 'SQL injection vulnerability detected in user login form allowing unauthorized database access'
    },
  ];

  const loadExample = (desc) => {
    setThreatInput(desc);
    showToast('Quick threat loaded! Click Analyze.', 'info');
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="glass-panel p-6 rounded-lg">
        <h1 className="text-4xl font-bold mb-2">
          <span className="text-neon-blue neon-glow-blue">🤖 CTIRA</span>
          <span className="text-white"> - AI Threat Intelligence & Analysis</span>
        </h1>
        <p className="text-gray-400">
          Advanced threat analysis with MITRE ATT&CK, CVE correlation, visualizations & AI chatbot
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Panel - Main Analysis */}
        <div className="lg:col-span-2 space-y-6">
          {/* CTIRA Status */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="glass-panel p-6 rounded-lg border border-neon-blue/30">
              <h3 className="text-lg font-semibold mb-4 text-neon-blue">🔌 Connection Status</h3>
              <div className="flex items-center space-x-3">
                <span className={`pulse-dot ${ctiraHealth?.status === 'healthy' ? 'bg-neon-green' : 'bg-neon-pink'}`}></span>
                <span className="text-xl font-bold">
                  {ctiraHealth?.status === 'healthy' ? 'CONNECTED' : 'DISCONNECTED'}
                </span>
              </div>
              <p className="text-sm text-gray-400 mt-2">
                Last checked: {new Date(ctiraHealth?.timestamp || Date.now()).toLocaleTimeString()}
              </p>
            </div>

            <div className="glass-panel p-6 rounded-lg border border-neon-pink/30">
              <h3 className="text-lg font-semibold mb-4 text-neon-pink">📊 Drift Status</h3>
              {driftMetrics ? (
                <>
                  <div className="flex items-center justify-between mb-2">
                    <span>Drift Score:</span>
                    <span className={`font-bold ${driftMetrics.drift_detected ? 'text-neon-pink' : 'text-neon-green'}`}>
                      {(driftMetrics.drift_score * 100).toFixed(1)}%
                    </span>
                  </div>
                  <p className="text-sm text-gray-400">{driftMetrics.recommendation}</p>
                </>
              ) : (
                <p className="text-gray-400">Loading drift metrics...</p>
              )}
            </div>
          </div>

          {/* Quick Threats */}
          <div className="glass-panel p-4">
            <h3 className="text-lg font-semibold text-neon-blue mb-3">⚡ Quick Threats</h3>
            <div className="grid grid-cols-2 gap-3">
              {quickExamples.map((threat, idx) => (
                <button
                  key={idx}
                  onClick={() => loadExample(threat.desc)}
                  className="p-3 bg-cyber-dark border border-neon-blue/30 rounded hover:border-neon-blue hover:bg-neon-blue/10 transition-all text-sm text-left"
                  title={threat.desc}
                >
                  {threat.label}
                </button>
              ))}
            </div>
          </div>

          {/* Threat Analyzer */}
          <div className="glass-panel p-6 rounded-lg">
            <h2 className="text-2xl font-bold mb-4 text-neon-blue">🔍 Threat Analyzer</h2>
            
            <textarea
              value={threatInput}
              onChange={(e) => setThreatInput(e.target.value)}
              placeholder="Describe the threat or security incident..."
              className="w-full h-32 bg-slate-900 border border-neon-blue/30 rounded p-4 text-white placeholder-gray-500 focus:border-neon-blue focus:outline-none resize-none mb-4"
            />

            <button
              onClick={analyzeThreat}
              disabled={loading}
              className="w-full bg-gradient-to-r from-neon-blue to-neon-purple px-6 py-3 rounded font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              {loading ? (
                <span className="flex items-center justify-center">
                  <span className="animate-spin mr-2">⚙️</span>
                  Analyzing with AI...
                </span>
              ) : '🚀 Analyze Threat'}
            </button>
          </div>

          {/* Analysis Results */}
          {analysis && (
            <>
              {/* Summary Cards */}
              <div className="grid grid-cols-3 gap-4">
                <div className="glass-panel p-4 text-center">
                  <div className="text-3xl font-bold text-neon-pink mb-1">
                    {analysis.severity}
                  </div>
                  <div className="text-gray-400 text-sm">Severity Level</div>
                </div>
                <div className="glass-panel p-4 text-center">
                  <div className="text-3xl font-bold text-neon-blue mb-1">
                    {analysis.threat_score || Math.round((analysis.confidence || 0.5) * 100)}
                  </div>
                  <div className="text-gray-400 text-sm">Threat Score</div>
                </div>
                <div className="glass-panel p-4 text-center">
                  <div className="text-3xl font-bold text-neon-green mb-1">
                    {analysis.analysis_confidence || (analysis.confidence ? `${Math.round(analysis.confidence * 100)}%` : 'medium')}
                  </div>
                  <div className="text-gray-400 text-sm">Confidence</div>
                </div>
              </div>

              {/* Analysis Text */}
              <div className="glass-panel p-6">
                <h3 className="text-xl font-semibold text-neon-blue mb-4">📊 AI Analysis</h3>
                <div className="text-gray-300 whitespace-pre-line leading-relaxed">
                  {analysis.analysis}
                </div>
              </div>

              {/* MITRE ATT&CK Techniques */}
              {analysis.mitre_techniques && analysis.mitre_techniques.length > 0 && (
                <div className="glass-panel p-6">
                  <h3 className="text-xl font-semibold text-neon-blue mb-4">🎯 MITRE ATT&CK Techniques</h3>
                  <div className="space-y-2 mb-6">
                    {analysis.mitre_techniques.map((tech, idx) => (
                      <div key={idx} className="flex items-center p-3 bg-cyber-dark rounded border border-neon-blue/20">
                        <span className="text-neon-blue font-mono font-semibold mr-3">{tech.id}</span>
                        <div className="flex-1">
                          <div className="text-white font-medium">{tech.name}</div>
                          <div className="text-gray-400 text-sm">Tactic: {tech.tactic}</div>
                        </div>
                      </div>
                    ))}
                  </div>

                  {/* MITRE Tactics Bar Chart */}
                  {getMitreChartData().length > 0 && (
                    <ResponsiveContainer width="100%" height={250}>
                      <BarChart data={getMitreChartData()}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                        <XAxis dataKey="name" stroke="#94a3b8" />
                        <YAxis stroke="#94a3b8" />
                        <Tooltip 
                          contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #00F3FF' }}
                          labelStyle={{ color: '#00F3FF' }}
                        />
                        <Bar dataKey="value" fill="#00F3FF" />
                      </BarChart>
                    </ResponsiveContainer>
                  )}
                </div>
              )}

              {/* CVEs */}
              {analysis.cves && analysis.cves.length > 0 && (
                <div className="glass-panel p-6">
                  <h3 className="text-xl font-semibold text-neon-pink mb-4">🔐 CVE Correlation</h3>
                  {analysis.cves.map((cve, idx) => (
                    <div key={idx} className="mb-4 p-4 bg-cyber-dark rounded border border-neon-pink/30">
                      <div className="flex justify-between items-start mb-2">
                        <span className="text-neon-pink font-mono font-bold">{cve.id}</span>
                        <span className="px-3 py-1 bg-neon-pink/20 text-neon-pink rounded text-sm font-semibold">
                          CVSS {cve.cvss_score}
                        </span>
                      </div>
                      <div className="text-white font-semibold mb-1">{cve.name}</div>
                      <div className="text-gray-400 text-sm mb-2">{cve.description}</div>
                      <div className="text-gray-500 text-xs">
                        <strong>Affected:</strong> {cve.affected}
                      </div>
                      <div className="text-neon-green text-xs mt-1">
                        <strong>Fix:</strong> {cve.remediation}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Attack Chain Timeline */}
              {analysis.attack_chain && analysis.attack_chain.length > 0 && (
                <div className="glass-panel p-6">
                  <h3 className="text-xl font-semibold text-neon-purple mb-4">⛓️ Attack Kill Chain</h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={getAttackChainData()}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                      <XAxis dataKey="phase" stroke="#94a3b8" />
                      <YAxis stroke="#94a3b8" />
                      <Tooltip 
                        contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #A855F7' }}
                        labelStyle={{ color: '#A855F7' }}
                      />
                      <Legend />
                      <Line type="monotone" dataKey="progress" stroke="#A855F7" strokeWidth={3} dot={{ fill: '#A855F7', r: 6 }} />
                    </LineChart>
                  </ResponsiveContainer>

                  <div className="mt-4 space-y-2">
                    {analysis.attack_chain.map((chain, idx) => (
                      <div key={idx} className="flex items-center p-2 bg-cyber-dark rounded">
                        <span className="w-20 text-neon-purple font-semibold text-sm">{chain.phase}</span>
                        <div className="flex-1">
                          <div className="text-white text-sm font-medium">{chain.tactic}</div>
                          <div className="text-gray-400 text-xs">{chain.technique} ({chain.technique_id})</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Threat Actor */}
              {analysis.threat_actor && (
                <div className="glass-panel p-6">
                  <h3 className="text-xl font-semibold text-neon-pink mb-4">👤 Threat Actor Profile</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-gray-400 text-sm">Name</div>
                      <div className="text-white font-semibold">{analysis.threat_actor.name}</div>
                    </div>
                    <div>
                      <div className="text-gray-400 text-sm">Type</div>
                      <div className="text-white font-semibold">{analysis.threat_actor.type}</div>
                    </div>
                    <div>
                      <div className="text-gray-400 text-sm">Origin</div>
                      <div className="text-white font-semibold">{analysis.threat_actor.origin}</div>
                    </div>
                    <div>
                      <div className="text-gray-400 text-sm">Confidence</div>
                      <div className="text-neon-green font-semibold uppercase">{analysis.threat_actor.confidence}</div>
                    </div>
                  </div>
                </div>
              )}

              {/* Recommendations */}
              {analysis.recommendations && analysis.recommendations.length > 0 && (
                <div className="glass-panel p-6">
                  <h3 className="text-xl font-semibold text-neon-green mb-4">✅ Recommendations</h3>
                  <ol className="space-y-2">
                    {analysis.recommendations.map((rec, idx) => (
                      <li key={idx} className="flex items-start">
                        <span className="text-neon-green mr-3 font-bold">{idx + 1}.</span>
                        <span className="text-gray-300">{rec}</span>
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </>
          )}
        </div>

        {/* Right Panel - AI Chatbot */}
        <div className="glass-panel p-6 flex flex-col" style={{ height: '800px' }}>
          <h3 className="text-xl font-semibold text-neon-green mb-4">💬 Cybersecurity AI Assistant</h3>
          
          {/* Chat Messages */}
          <div className="flex-1 overflow-y-auto mb-4 space-y-3">
            {chatMessages.length === 0 && (
              <div className="text-gray-400 text-center mt-8">
                <div className="text-4xl mb-3">🤖</div>
                <p>Ask me anything about cybersecurity!</p>
                <p className="text-sm mt-2">Try: "What is SQL injection?" or "How does MITRE ATT&CK help?"</p>
              </div>
            )}

            {chatMessages.map((msg, idx) => (
              <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[80%] p-3 rounded-lg ${
                  msg.role === 'user' 
                    ? 'bg-neon-blue/20 border border-neon-blue/50 text-white' 
                    : 'bg-cyber-dark border border-neon-green/50 text-gray-200'
                }`}>
                  <div className="text-sm mb-1 whitespace-pre-wrap">{msg.content}</div>
                  {msg.code_example && (
                    <pre className="mt-2 p-2 bg-black/50 rounded text-xs text-neon-green overflow-x-auto">
                      <code>{msg.code_example}</code>
                    </pre>
                  )}
                  {msg.resources && msg.resources.length > 0 && (
                    <div className="mt-2 text-xs text-gray-400">
                      <strong>Resources:</strong> {msg.resources.join(', ')}
                    </div>
                  )}
                  <div className="text-xs text-gray-500 mt-1">{msg.timestamp}</div>
                </div>
              </div>
            ))}

            {chatLoading && (
              <div className="flex justify-start">
                <div className="bg-cyber-dark border border-neon-green/50 p-3 rounded-lg">
                  <span className="animate-pulse">🤖 Thinking...</span>
                </div>
              </div>
            )}
          </div>

          {/* Chat Input */}
          <div className="flex space-x-2">
            <input
              type="text"
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && !chatLoading && sendChatMessage()}
              placeholder="Ask about cybersecurity..."
              className="flex-1 bg-slate-900 border border-neon-green/30 rounded px-4 py-2 text-white placeholder-gray-500 focus:border-neon-green focus:outline-none"
              disabled={chatLoading}
            />
            <button
              onClick={sendChatMessage}
              disabled={chatLoading || !chatInput.trim()}
              className="bg-neon-green text-black px-4 py-2 rounded font-semibold hover:bg-neon-green/90 disabled:opacity-50"
            >
              ➤
            </button>
          </div>
        </div>
      </div>

      {/* Toast Notifications */}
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

export default CTIRAIntegration;
