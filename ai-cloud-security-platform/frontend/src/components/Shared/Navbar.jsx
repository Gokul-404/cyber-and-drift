import { Link, useLocation } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { apiService } from '../../services/api';

const Navbar = () => {
  const location = useLocation();
  const [systemStatus, setSystemStatus] = useState('CHECKING');

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await apiService.health();
        setSystemStatus(response.data.status === 'healthy' || response.data.status === 'unreachable' ? 'ONLINE' : 'DEGRADED');
      } catch (error) {
        setSystemStatus('OFFLINE');
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  const navItems = [
    { path: '/', label: 'Dashboard', icon: '📊' },
    { path: '/drift', label: 'Drift Monitor', icon: '📈' },
    { path: '/threats', label: 'Threats', icon: '🛡️' },
    { path: '/ctira', label: 'CTIRA', icon: '🤖' },
    { path: '/models', label: 'Models', icon: '🧠' },
  ];

  const isActive = (path) => location.pathname === path;

  return (
    <nav className="glass-panel sticky top-0 z-40 border-b border-neon-blue/20">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="text-xl font-bold glitch-subtle" data-text="AIGUARD">
              <span className="text-neon-blue">AI</span>
              <span className="text-neon-pink">GUARD</span>
            </div>
          </div>

          {/* Navigation */}
          <div className="flex items-center space-x-1">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-4 py-2 rounded-lg transition-all duration-200 interactive-card ${
                  isActive(item.path)
                    ? 'bg-neon-blue/10 text-neon-blue'
                    : 'text-gray-400 hover:text-neon-blue hover:bg-neon-blue/5'
                }`}
              >
                <span className="mr-2">{item.icon}</span>
                {item.label}
              </Link>
            ))}
          </div>

          {/* Status */}
          <div className="flex items-center space-x-2">
            <span className="pulse-dot"></span>
            <span className={`text-sm font-mono ${
              systemStatus === 'ONLINE' ? 'text-neon-green' : 'text-neon-pink'
            }`}>
              {systemStatus}
            </span>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;