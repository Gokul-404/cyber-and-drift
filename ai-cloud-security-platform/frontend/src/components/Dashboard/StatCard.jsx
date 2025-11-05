const StatCard = ({ title, value, icon, color, trend }) => {
  const colorClasses = {
    blue: 'from-neon-blue/10 to-neon-blue/5 border-neon-blue/30 text-neon-blue',
    pink: 'from-neon-pink/10 to-neon-pink/5 border-neon-pink/30 text-neon-pink',
    purple: 'from-neon-purple/10 to-neon-purple/5 border-neon-purple/30 text-neon-purple',
    green: 'from-neon-green/10 to-neon-green/5 border-neon-green/30 text-neon-green',
  };

  return (
    <div className={`glass-panel p-5 rounded-lg border bg-gradient-to-br ${colorClasses[color] || colorClasses.blue} interactive-card hologram`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-gray-400 text-sm mb-1">{title}</p>
          <p className="text-2xl font-bold mb-2">{value}</p>
          <p className="text-xs text-gray-500">{trend}</p>
        </div>
        <div className="text-3xl opacity-40">{icon}</div>
      </div>
    </div>
  );
};

export default StatCard;