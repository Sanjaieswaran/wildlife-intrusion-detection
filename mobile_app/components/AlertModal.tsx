import React from 'react';
import { Alert } from '../types';
import { WarningIcon } from './Icons';

interface AlertModalProps {
  alert: Alert;
  onDismiss: () => void;
}

const AlertModal: React.FC<AlertModalProps> = ({ alert, onDismiss }) => {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50 p-4 animate-fadeIn" role="alertdialog" aria-modal="true" aria-labelledby="alert-title" aria-describedby="alert-description">
      <div className="bg-red-50 dark:bg-gray-900 rounded-2xl shadow-2xl border-4 border-red-500 max-w-lg w-full transform animate-scaleIn">
        <div className="p-6 text-center border-b-2 border-red-200 dark:border-red-800">
          <WarningIcon className="w-20 h-20 text-red-500 mx-auto animate-pulse" />
          <h2 id="alert-title" className="text-3xl font-extrabold text-red-700 dark:text-red-400 mt-4">WILDLIFE ALERT</h2>
          <p id="alert-description" className="text-lg font-semibold text-gray-800 dark:text-gray-200 mt-2">{alert.message}</p>
        </div>
        
        <div className="px-6 py-4 bg-white dark:bg-gray-800 max-h-48 overflow-y-auto">
           <h3 className="font-bold text-gray-800 dark:text-gray-100">AI-Generated Safety Instructions:</h3>
           <ul className="list-disc list-inside mt-2 text-gray-600 dark:text-gray-300 space-y-1">
             {alert.safetyTips.split('\n').map((tip, index) => (
                tip.trim() && <li key={index}>{tip.replace(/^- /, '')}</li>
             ))}
           </ul>
        </div>
        
        <div className="p-6 bg-red-100 dark:bg-gray-900 rounded-b-xl">
          <button
            onClick={onDismiss}
            className="w-full py-3 px-4 bg-red-600 text-white font-bold rounded-lg shadow-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 dark:ring-offset-gray-900 transition-all text-lg"
            aria-label="Acknowledge and dismiss alert"
          >
            ACKNOWLEDGE & DISMISS
          </button>
        </div>
      </div>
    </div>
  );
};

export default AlertModal;