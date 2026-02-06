import React, { useState } from 'react';
import { useAuth } from '../auth/useAuth';
import { PawIcon, UserIcon } from './Icons';

const LoginPage: React.FC = () => {
  const [username, setUsername] = useState('');
  const { login } = useAuth();
  const [error, setError] = useState('');

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    if (!username.trim()) {
      setError('Username cannot be empty.');
      return;
    }
    if (username.trim().length < 3) {
      setError('Username must be at least 3 characters.');
      return;
    }
    setError('');
    login(username);
  };

  return (
    <div className="min-h-screen bg-light dark:bg-dark flex flex-col items-center justify-center p-4">
      <div className="w-full max-w-sm">
        <div className="flex flex-col items-center mb-8">
            <div className="bg-primary p-4 rounded-full mb-4">
              <PawIcon className="w-12 h-12 text-white" />
            </div>
            <h1 className="text-3xl font-bold text-primary dark:text-secondary">Wildlife Intrusion Alert</h1>
            <p className="text-gray-600 dark:text-gray-400 mt-2">Sign in to continue</p>
        </div>
      
        <div className="bg-white dark:bg-gray-800 p-8 rounded-2xl shadow-2xl">
          <form onSubmit={handleLogin} className="space-y-6">
            <div>
              <label htmlFor="username" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Username
              </label>
              <div className="relative">
                 <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <UserIcon className="h-5 w-5 text-gray-400" />
                 </div>
                <input
                  id="username"
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="w-full pl-10 p-3 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-secondary focus:border-secondary transition"
                  placeholder="Enter your name"
                  autoFocus
                />
              </div>
            </div>

            {error && <p className="text-sm text-red-500 text-center">{error}</p>}

            <button
              type="submit"
              className="w-full py-3 px-4 bg-primary text-white font-semibold rounded-lg shadow-md hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary disabled:bg-gray-400 dark:disabled:bg-gray-600 transition-colors"
            >
              Login
            </button>
          </form>
        </div>
         <p className="text-center text-xs text-gray-400 dark:text-gray-500 mt-8">
            This is a demo application. Your session is stored locally and is not shared.
          </p>
      </div>
    </div>
  );
};

export default LoginPage;