import { useState, useEffect } from 'react';

const ActivityFeed = () => {
  const [activities] = useState([
    { id: 1, type: 'drift', message: 'CTIRA model drift check completed', time: '2 min ago', status: 'success' },
    { id: 2, type: 'threat', message: 'No new threats detected', time: '5 min ago', status: 'info' },
    { id: 3, type: 'system', message: 'System health check passed', time: '10 min ago', status: 'success' },
  ]);

  const getIcon = (type) => {
    const icons = {
      drift: '📊',
      threat: '🛡️',
      system: '⚙️',
      alert: '⚠️'
    };
    return icons[type] || '📝';
  };

  const getStatusColor = (status) => {
    const colors = {
      success: 'text-neon-green',
      warning: 'text-yellow-500',
      error: 'text-neon-pink',
      info: 'text-neon-blue'
    };
    return colors[status] || colors.info;
  };

  return (
    <div className="space-y-3 max-h-96 overflow-y-auto">
      {activities.map((activity) => (
        <div
          key={activity.id}
          className="p-3 rounded-lg bg-gradient-to-r from-white/5 to-white/0 border border-white/5 
                     hover:border-neon-blue/30 transition-all duration-200"
        >
          <div className="flex items-start space-x-3">
            <span className="text-xl">{getIcon(activity.type)}</span>
            <div className="flex-1">
              <p className={`font-medium text-sm ${getStatusColor(activity.status)}`}>
                {activity.message}
              </p>
              <p className="text-xs text-gray-500 mt-1">{activity.time}</p>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default ActivityFeed;