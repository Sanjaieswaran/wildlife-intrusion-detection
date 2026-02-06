import React, { useState } from 'react';
import { Coordinates, User } from '../types';
import { generateSafetyTips } from '../services/geminiService';
import { SendIcon, SpinnerIcon } from './Icons';

interface AlertSenderProps {
  userLocation: Coordinates;
  currentUser: User;
  onSendAlert: (alert: {
    origin: Coordinates;
    message: string;
    radius: number;
    safetyTips: string;
    userId: string;
  }) => void;
}

const AlertSender: React.FC<AlertSenderProps> = ({ userLocation, currentUser, onSendAlert }) => {
  const [message, setMessage] = useState('');
  const [radius, setRadius] = useState(10);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) {
      setError('Alert message cannot be empty.');
      return;
    }
    setError('');
    setIsLoading(true);

    try {
      const safetyTips = await generateSafetyTips(message);
      onSendAlert({
        origin: userLocation,
        message,
        radius,
        safetyTips,
        userId: currentUser.username,
      });
      setMessage('');
      setRadius(10);
    } catch (apiError) {
      setError('Failed to send alert. Please try again.');
      console.error(apiError);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-lg h-full">
      <h2 className="text-2xl font-bold mb-4 text-primary dark:text-secondary">Report a Wildlife Sighting</h2>
      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label htmlFor="message" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Alert Message
          </label>
          <textarea
            id="message"
            rows={4}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            className="w-full p-3 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-secondary focus:border-secondary transition"
            placeholder="e.g., Elephant herd spotted near the highway."
            disabled={isLoading}
          />
        </div>

        <div>
          <label htmlFor="radius" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Broadcast Radius: <span className="font-bold text-secondary">{radius} km</span>
          </label>
          <input
            id="radius"
            type="range"
            min="1"
            max="50"
            value={radius}
            onChange={(e) => setRadius(Number(e.target.value))}
            className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-lg appearance-none cursor-pointer accent-secondary"
            disabled={isLoading}
          />
        </div>
        
        {error && <p className="text-sm text-red-500">{error}</p>}

        <button
          type="submit"
          disabled={isLoading || !message.trim()}
          className="w-full flex items-center justify-center py-3 px-4 bg-primary text-white font-semibold rounded-lg shadow-md hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary disabled:bg-gray-400 dark:disabled:bg-gray-600 disabled:cursor-not-allowed transition-all duration-300"
        >
          {isLoading ? (
            <>
              <SpinnerIcon className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" />
              Sending Alert...
            </>
          ) : (
            <>
              <SendIcon className="w-5 h-5 mr-2" />
              Send Wildlife Alert
            </>
          )}
        </button>
      </form>
    </div>
  );
};

export default AlertSender;