import { useEffect } from 'react';

const Toast = ({ message, type = 'info', onClose }) => {
  useEffect(() => {
    const timer = setTimeout(() => {
      onClose();
    }, 3000);
    
    return () => clearTimeout(timer);
  }, [onClose]);

  const getStyles = () => {
    switch (type) {
      case 'success':
        return 'bg-neon-green/10 border-neon-green/50 text-neon-green';
      case 'error':
        return 'bg-neon-pink/10 border-neon-pink/50 text-neon-pink';
      case 'warning':
        return 'bg-yellow-500/10 border-yellow-500/50 text-yellow-500';
      default:
        return 'bg-neon-blue/10 border-neon-blue/50 text-neon-blue';
    }
  };

  const getIcon = () => {
    switch (type) {
      case 'success':
        return '✅';
      case 'error':
        return '❌';
      case 'warning':
        return '⚠️';
      default:
        return 'ℹ️';
    }
  };

  return (
    <div className={`fixed bottom-6 right-6 p-4 rounded-lg border ${getStyles()} 
                    animate-slideIn z-50 shadow-lg min-w-80 max-w-md`}>
      <div className="flex items-center space-x-3">
        <span className="text-xl">{getIcon()}</span>
        <p className="flex-1 font-medium">{message}</p>
        <button 
          onClick={onClose}
          className="text-gray-400 hover:text-white transition-colors ml-2"
        >
          ✕
        </button>
      </div>
    </div>
  );
};

export default Toast;