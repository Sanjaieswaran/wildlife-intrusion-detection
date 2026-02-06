import React, { useMemo } from 'react';
import { Alert, Coordinates } from '../types';
import { getDistance } from '../utils/geolocation';
import { InfoIcon, PinIcon, UserIcon } from './Icons';

interface AlertsDisplayProps {
  allAlerts: Alert[];
  userLocation: Coordinates;
}

const AlertCard: React.FC<{ alert: Alert; distance: number }> = ({ alert, distance }) => {
  const timeAgo = (timestamp: number) => {
    const seconds = Math.floor((new Date().getTime() - timestamp) / 1000);
    if (seconds < 60) return "Just now";
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}m ago`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `${hours}h ago`;
    const days = Math.floor(hours / 24);
    return `${days}d ago`;
  };
    
  return (
    <div className="bg-white dark:bg-gray-800 p-5 rounded-xl shadow-lg border-l-4 border-accent transition-transform hover:scale-105 duration-300">
      <div className="flex justify-between items-start mb-2">
        <p className="text-lg font-semibold text-dark dark:text-light pr-4">{alert.message}</p>
        <div className="flex-shrink-0 flex items-center text-sm text-gray-500 dark:text-gray-400 bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded-full">
          <PinIcon className="w-4 h-4 mr-1" />
          <span>{distance.toFixed(1)} km</span>
        </div>
      </div>
       <div className="flex justify-between items-center text-xs text-gray-400 dark:text-gray-500 mb-4">
        <span>{timeAgo(alert.timestamp)}</span>
         <div className="flex items-center">
           <UserIcon className="w-3 h-3 mr-1" />
           <span>Reported by {alert.userId}</span>
         </div>
      </div>


      <div className="mt-4 bg-blue-50 dark:bg-blue-900/50 p-4 rounded-lg">
        <h4 className="text-sm font-bold text-secondary dark:text-blue-400 mb-2 flex items-center">
          <InfoIcon className="w-5 h-5 mr-2" />
          AI-Generated Safety Tips
        </h4>
        <ul className="list-none space-y-1 text-sm text-gray-700 dark:text-gray-300">
          {alert.safetyTips.split('\n').map((tip, index) => (
            tip.trim() && <li key={index} className="flex items-start"><span className="mr-2 mt-1">-</span><span>{tip.replace(/^- /, '')}</span></li>
          ))}
        </ul>
      </div>
    </div>
  );
};

const AlertsDisplay: React.FC<AlertsDisplayProps> = ({ allAlerts, userLocation }) => {
  const relevantAlerts = useMemo(() => {
    return allAlerts
      .map(alert => {
        const distance = getDistance(userLocation, alert.origin);
        return { ...alert, distance };
      })
      .filter(alert => alert.distance <= alert.radius)
      .sort((a, b) => b.timestamp - a.timestamp);
  }, [allAlerts, userLocation]);

  return (
    <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-lg h-full">
      <h2 className="text-2xl font-bold mb-4 text-primary dark:text-secondary">Nearby Wildlife Alerts</h2>
      <div className="space-y-4 max-h-[60vh] overflow-y-auto pr-2">
        {relevantAlerts.length > 0 ? (
          relevantAlerts.map(alert => <AlertCard key={alert.id} alert={alert} distance={alert.distance} />)
        ) : (
          <div className="text-center py-10">
            <p className="text-gray-500 dark:text-gray-400">No wildlife alerts in your area.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default AlertsDisplay;