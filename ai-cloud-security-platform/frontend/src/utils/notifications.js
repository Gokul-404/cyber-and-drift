/**
 * Real-time Notification System
 * Provides browser notifications, sound alerts, and toast messages
 */

// Request notification permission
export const requestNotificationPermission = async () => {
  if ('Notification' in window && Notification.permission === 'default') {
    await Notification.requestPermission();
  }
};

// Show browser notification
export const showBrowserNotification = (title, options = {}) => {
  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification(title, {
      icon: '/favicon.ico',
      badge: '/favicon.ico',
      ...options
    });
  }
};

// Play alert sound
export const playAlertSound = (severity = 'MEDIUM') => {
  const audioContext = new (window.AudioContext || window.webkitAudioContext)();
  const oscillator = audioContext.createOscillator();
  const gainNode = audioContext.createGain();

  oscillator.connect(gainNode);
  gainNode.connect(audioContext.destination);

  // Different frequencies for different severities
  const frequencies = {
    CRITICAL: 880, // High pitch
    HIGH: 660,
    MEDIUM: 440,
    LOW: 220 // Low pitch
  };

  oscillator.frequency.value = frequencies[severity] || 440;
  oscillator.type = 'sine';

  gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
  gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);

  oscillator.start(audioContext.currentTime);
  oscillator.stop(audioContext.currentTime + 0.5);
};

// Show threat alert
export const showThreatAlert = (threat) => {
  const { severity, description, url } = threat;

  // Play sound for HIGH and CRITICAL
  if (severity === 'CRITICAL' || severity === 'HIGH') {
    playAlertSound(severity);
  }

  // Show browser notification
  showBrowserNotification(`${severity} Threat Detected`, {
    body: description || 'Security threat detected',
    tag: 'threat-alert',
    requireInteraction: severity === 'CRITICAL',
    icon: '/shield-icon.png'
  });
};

// Show cloud security alert
export const showCloudAlert = (finding) => {
  const { severity, issue, resource } = finding;

  if (severity === 'CRITICAL' || severity === 'HIGH') {
    playAlertSound(severity);
    
    showBrowserNotification(`${severity} Cloud Security Issue`, {
      body: `${issue} - ${resource}`,
      tag: 'cloud-alert',
      requireInteraction: severity === 'CRITICAL'
    });
  }
};

// Toast notification component (returns JSX)
export const createToastNotification = (message, type = 'info') => {
  const colors = {
    success: 'bg-neon-green/20 border-neon-green text-neon-green',
    error: 'bg-neon-pink/20 border-neon-pink text-neon-pink',
    warning: 'bg-yellow-500/20 border-yellow-500 text-yellow-500',
    info: 'bg-neon-blue/20 border-neon-blue text-neon-blue'
  };

  return {
    id: Date.now(),
    message,
    type,
    color: colors[type] || colors.info,
    timestamp: new Date().toLocaleTimeString()
  };
};

// Initialize notification system on app load
export const initNotificationSystem = () => {
  requestNotificationPermission();
  console.log('🔔 Notification system initialized');
};
