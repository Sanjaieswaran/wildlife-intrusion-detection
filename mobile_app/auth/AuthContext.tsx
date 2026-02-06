import React, { createContext, useState, useEffect, ReactNode } from 'react';
import { User } from '../types';

interface AuthContextType {
  currentUser: User | null;
  login: (username: string) => void;
  logout: () => void;
}

export const AuthContext = createContext<AuthContextType | undefined>(undefined);

const USER_SESSION_KEY = 'wildlife_alert_user_session';

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [currentUser, setCurrentUser] = useState<User | null>(() => {
    try {
      const storedUser = window.sessionStorage.getItem(USER_SESSION_KEY);
      return storedUser ? JSON.parse(storedUser) : null;
    } catch (error) {
      console.error('Failed to parse user from sessionStorage', error);
      return null;
    }
  });

  useEffect(() => {
    try {
      if (currentUser) {
        window.sessionStorage.setItem(USER_SESSION_KEY, JSON.stringify(currentUser));
      } else {
        window.sessionStorage.removeItem(USER_SESSION_KEY);
      }
    } catch (error) {
      console.error('Failed to save user to sessionStorage', error);
    }
  }, [currentUser]);

  const login = (username: string) => {
    if (username.trim()) {
      setCurrentUser({ username });
    }
  };

  const logout = () => {
    setCurrentUser(null);
  };

  return (
    <AuthContext.Provider value={{ currentUser, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};