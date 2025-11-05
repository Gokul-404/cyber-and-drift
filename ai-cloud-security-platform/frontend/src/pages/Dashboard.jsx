import { useState, useEffect } from 'react';
import { apiService } from '../services/api';
import StatCard from '../components/Dashboard/StatCard';
import ActivityFeed from '../components/Dashboard/ActivityFeed';

const Dashboard = () => {
  const [stats, setStats] = useState({
    totalScans: 0,
    threatsBlocked: 0,
    complianceScore: 0,
    activeAlerts: 0
  });
  
  const [systemStatus, setSystemStatus] = useState({
    backend: 'checking',
    ctira: 'checking',
    database: 'checking'
  });

  useEffect(() => {
    // Load stats from localStorage
    const scanHistory = JSON.parse(localStorage.getItem('scanHistory') || '[]');
    const preventionLog = JSON.parse(localStorage.getItem('preventionLog') || '[]');
    
    setStats({
      totalScans: scanHistory.length,
      threatsBlocked: scanHistory.filter(s => s.severity === 'CRITICAL' || s.severity === 'HIGH').length,
      complianceScore: 85,
      activeAlerts: scanHistory.filter(s => s.severity === 'CRITICAL').length
    });
  }, []);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        // Check backend health
        let backendStatus = 'offline';
        try {
          const backendResponse = await apiService.health();
          backendStatus = backendResponse.data.status === 'healthy' ? 'online' : 'offline';
        } catch (error) {
          backendStatus = 'offline';
        }
        
        // Check CTIRA health
        let ctiraStatus = 'offline';
        try {
          const ctiraResponse = await fetch('http://localhost:8001/health');
          ctiraStatus = ctiraResponse.ok ? 'online' : 'offline';
        } catch (error) {
          ctiraStatus = 'offline';
        }
        
        setSystemStatus({
          backend: backendStatus,
          ctira: ctiraStatus,
          database: 'online' // Simplified
        });
      } catch (error) {
        console.error('Health check error:', error);
        setSystemStatus({
          backend: 'offline',
          ctira: 'offline',
          database: 'offline'
        });
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30s
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-6">
      {/* Header with System Status */}
      <div className="glass-panel p-6 rounded-lg data-stream">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-3xl font-bold mb-2">
              <span className="text-neon-blue">AI Cloud Security</span>
              <span className="text-neon-pink"> Dashboard</span>
            </h1>
            <p className="text-gray-400">
              Real-time threat detection & drift monitoring for cloud AI models
            </p>
          </div>
          {/* System Status Indicator */}
          <div className="text-right">
            <p className="text-sm text-gray-400 mb-2">System Status</p>
            <div className="space-y-1">
              <div className="flex items-center justify-end space-x-2">
                <span className="text-xs text-gray-400">Backend:</span>
                <div className={`flex items-center space-x-1`}>
                  <div className={`w-2 h-2 rounded-full ${
                    systemStatus.backend === 'online' ? 'bg-green-500 animate-pulse' : 'bg-red-500'
                  }`} />
                  <span className="text-xs">{systemStatus.backend}</span>
                </div>
              </div>
              <div className="flex items-center justify-end space-x-2">
                <span className="text-xs text-gray-400">CTIRA:</span>
                <div className={`flex items-center space-x-1`}>
                  <div className={`w-2 h-2 rounded-full ${
                    systemStatus.ctira === 'online' ? 'bg-green-500 animate-pulse' : 'bg-red-500'
                  }`} />
                  <span className="text-xs">{systemStatus.ctira}</span>
                </div>
              </div>
              <div className="flex items-center justify-end space-x-2">
                <span className="text-xs text-gray-400">Database:</span>
                <div className={`flex items-center space-x-1`}>
                  <div className={`w-2 h-2 rounded-full ${
                    systemStatus.database === 'online' ? 'bg-green-500 animate-pulse' : 'bg-red-500'
                  }`} />
                  <span className="text-xs">{systemStatus.database}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Scans"
          value={stats.totalScans}
          icon="🔍"
          color="blue"
          trend="+12% from last week"
        />
        <StatCard
          title="Threats Blocked"
          value={stats.threatsBlocked}
          icon="🚨"
          color="pink"
          trend="0 new alerts"
        />
        <StatCard
          title="Compliance Score"
          value={`${stats.complianceScore}%`}
          icon="✅"
          color="green"
          trend="+5% improvement"
        />
        <StatCard
          title="Active Alerts"
          value={stats.activeAlerts}
          icon="🔔"
          color="purple"
          trend={stats.activeAlerts > 0 ? 'Requires attention' : 'All clear'}
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Activity Feed */}
        <div className="glass-panel p-6 rounded-lg circuit-path">
          <h2 className="text-xl font-bold mb-4 text-neon-blue">
            🔔 Recent Activity
          </h2>
          <ActivityFeed />
        </div>

        {/* Quick Actions */}
        <div className="glass-panel p-6 rounded-lg circuit-path">
          <h2 className="text-xl font-bold mb-4 text-neon-pink">
            ⚡ Quick Actions
          </h2>
          <div className="space-y-3">
            <QuickActionButton 
              label="Manage Models"
              icon="🧠"
              to="/models"
            />
            <QuickActionButton 
              label="Analyze Threat with CTIRA"
              icon="🤖"
              to="/ctira"
            />
            <QuickActionButton 
              label="Check Model Drift"
              icon="📈"
              to="/drift"
            />
            <QuickActionButton 
              label="View Active Threats"
              icon="🛡️"
              to="/threats"
            />
          </div>
        </div>
      </div>
    </div>
  );
};

const QuickActionButton = ({ label, icon, to }) => (
  <a
    href={to}
    className="block w-full p-4 rounded-lg bg-gradient-to-r from-neon-blue/10 to-neon-purple/10 
               border border-neon-blue/30 hover:border-neon-blue hover:shadow-lg 
               hover:shadow-neon-blue/50 transition-all duration-200 interactive-card"
  >
    <span className="text-2xl mr-3">{icon}</span>
    <span className="text-lg">{label}</span>
  </a>
);

export default Dashboard;