import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Alert, User } from './types';
import { useGeolocation } from './hooks/useGeolocation';
import { getDistance } from './utils/geolocation';
import AlertSender from './components/AlertSender';
import AlertsDisplay from './components/AlertsDisplay';
import AlertModal from './components/AlertModal';
import LoginPage from './components/LoginPage';
import { LocationIcon, WarningIcon, PawIcon, LogoutIcon } from './components/Icons';
import { socketService } from './src/services/socketService';
import { useAuth } from './auth/useAuth';

const ALERTS_STORAGE_KEY = 'wildlife-intrusion-alerts'; // Changed key for clarity
const SHOWN_ALERTS_KEY = 'shown-wildlife-alerts';

// Base64 encoded WAV file for a simple, attention-grabbing alarm sound
const ALARM_SOUND_DATA_URI = 'data:audio/wav;base64,UklGRigAAABXQVZFZm10IBIAAAABAAEARKwAAIhYAQACABAAAABkYXRhAgAAAAEA';


const App: React.FC = () => {
  const { currentUser, logout } = useAuth();
  const { location, error, requestLocation } = useGeolocation();
  const [alerts, setAlerts] = useState<Alert[]>(() => {
    try {
      const storedAlerts = window.localStorage.getItem(ALERTS_STORAGE_KEY);
      return storedAlerts ? JSON.parse(storedAlerts) : [];
    } catch (error) {
      console.error("Failed to parse alerts from localStorage", error);
      return [];
    }
  });

  const [activeAlert, setActiveAlert] = useState<Alert | null>(null);
  const [shownAlertIds, setShownAlertIds] = useState<Set<string>>(() => {
    try {
      const storedIds = window.sessionStorage.getItem(SHOWN_ALERTS_KEY);
      return storedIds ? new Set(JSON.parse(storedIds)) : new Set();
    } catch {
      return new Set();
    }
  });
  const audioRef = useRef<HTMLAudioElement>(null);

  useEffect(() => {
    if (currentUser) {
      socketService.connect();

      socketService.on('animal_alert', (data: any) => {
        console.log('Received animal alert:', data);
        const newAlert: Alert = {
          id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
          type: data.type,
          timestamp: new Date(data.timestamp).getTime(),
          origin: { latitude: 0, longitude: 0 }, // Placeholder, as backend doesn't send this
          radius: 1000, // Placeholder
          message: data.details,
          sender: { id: 'backend', username: 'System' }
        };
        setAlerts(prevAlerts => [newAlert, ...prevAlerts]);
      });

      return () => {
        socketService.off('animal_alert');
        socketService.disconnect();
      };
    }
  }, [currentUser]);

  useEffect(() => {
    try {
      window.localStorage.setItem(ALERTS_STORAGE_KEY, JSON.stringify(alerts));
    } catch (error) {
      console.error("Failed to save alerts to localStorage", error);
    }
  }, [alerts]);
  
  useEffect(() => {
    const handleStorageChange = (event: StorageEvent) => {
      if (event.key === ALERTS_STORAGE_KEY && event.newValue) {
        try {
          setAlerts(JSON.parse(event.newValue));
        } catch (error) {
          console.error("Failed to parse alerts from storage event", error);
        }
      }
    };
    window.addEventListener('storage', handleStorageChange);
    return () => {
      window.removeEventListener('storage', handleStorageChange);
    };
  }, []);
  
  useEffect(() => {
    if (!location || activeAlert || !currentUser) return;

    const newRelevantAlerts = alerts
      .map(alert => ({ ...alert, distance: getDistance(location, alert.origin) }))
      .filter(alert => alert.distance <= alert.radius && !shownAlertIds.has(alert.id))
      .sort((a, b) => b.timestamp - a.timestamp);

    if (newRelevantAlerts.length > 0) {
      const latestAlert = newRelevantAlerts[0];
      setActiveAlert(latestAlert);
      audioRef.current?.play().catch(e => console.error("Audio playback failed.", e));
      document.body.classList.add('modal-open');
    }
  }, [alerts, location, shownAlertIds, activeAlert, currentUser]);


  const handleSendAlert = useCallback((alert: Omit<Alert, 'id' | 'timestamp'>) => {
    const newAlert: Alert = {
      ...alert,
      id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      timestamp: Date.now(),
    };
    setAlerts(prevAlerts => [newAlert, ...prevAlerts]);
  }, []);
  
  const handleDismissAlert = () => {
    if (activeAlert) {
      audioRef.current?.pause();
      if (audioRef.current) audioRef.current.currentTime = 0;
      
      const newShownIds = new Set(shownAlertIds).add(activeAlert.id);
      setShownAlertIds(newShownIds);
      try {
        window.sessionStorage.setItem(SHOWN_ALERTS_KEY, JSON.stringify(Array.from(newShownIds)));
      } catch (e) {
        console.error("Failed to save shown alert IDs", e);
      }
      
      setActiveAlert(null);
      document.body.classList.remove('modal-open');
    }
  };

  if (!currentUser) {
    return <LoginPage />;
  }

  const renderContent = () => {
    if (error) {
      return (
        <div className="text-center p-8 bg-red-100 dark:bg-red-900 border border-red-400 dark:border-red-700 rounded-lg max-w-md mx-auto">
          <WarningIcon className="w-12 h-12 text-red-500 dark:text-red-400 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-red-800 dark:text-red-200">Location Access Denied</h2>
          <p className="text-red-600 dark:text-red-300 mt-2">
            This application requires location access. Please enable it in your browser settings and refresh.
          </p>
          <button
            onClick={requestLocation}
            className="mt-4 px-4 py-2 bg-primary text-white font-semibold rounded-lg hover:bg-blue-800 transition-colors"
          >
            Retry
          </button>
        </div>
      );
    }

    if (!location) {
      return (
        <div className="text-center p-8">
          <LocationIcon className="w-12 h-12 text-secondary dark:text-blue-400 mx-auto mb-4 animate-pulse" />
          <h2 className="text-xl font-bold text-dark dark:text-light">Acquiring Location...</h2>
          <p className="text-gray-600 dark:text-gray-400 mt-2">
            Please wait while we determine your current location.
          </p>
        </div>
      );
    }

    return (
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <AlertSender userLocation={location} onSendAlert={handleSendAlert} currentUser={currentUser} />
        <AlertsDisplay allAlerts={alerts} userLocation={location} />
      </div>
    );
  };
  
  return (
    <div className="min-h-screen bg-light dark:bg-dark text-dark dark:text-light font-sans">
      <audio ref={audioRef} src={ALARM_SOUND_DATA_URI} loop />
      {activeAlert && <AlertModal alert={activeAlert} onDismiss={handleDismissAlert} />}
      
      <header className="bg-white dark:bg-gray-800 shadow-md">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-3">
            <div className="bg-primary p-2 rounded-full">
              <PawIcon className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-primary dark:text-secondary">Wildlife Intrusion Alert</h1>
          </div>
          <div className="flex items-center space-x-4">
             <span className="text-sm text-gray-600 dark:text-gray-300 hidden sm:block">
               Welcome, <span className="font-bold">{currentUser.username}</span>
             </span>
            <button 
              onClick={logout} 
              className="flex items-center space-x-2 text-sm text-gray-500 dark:text-gray-400 hover:text-primary dark:hover:text-secondary transition-colors"
              aria-label="Logout"
            >
              <LogoutIcon className="w-5 h-5" />
              <span className="hidden sm:inline">Logout</span>
            </button>
          </div>
        </div>
      </header>
      <main className="container mx-auto p-4 sm:p-6 lg:p-8">
        {renderContent()}
      </main>
    </div>
  );
};

export default App;