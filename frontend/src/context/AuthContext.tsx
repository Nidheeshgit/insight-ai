import React, { createContext, useContext, useState, useEffect } from 'react';
import type { User, AuthResponse, MessageResponse } from '../types';
import { authApi, setAuthToken, getAuthToken } from '../services/api';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  loginWithPassword: (email: string, password: string) => Promise<AuthResponse>;
  signupWithPassword: (fullName: string, email: string, password: string) => Promise<MessageResponse>;
  loginWithGoogle: (idToken: string) => Promise<AuthResponse>;
  sendOtp: (email: string, purpose?: 'signup' | 'login' | 'password_reset') => Promise<MessageResponse>;
  verifyOtp: (
    email: string,
    otp: string,
    purpose?: 'signup' | 'login' | 'password_reset',
    fullName?: string
  ) => Promise<AuthResponse>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const initAuth = async () => {
    setIsLoading(true);
    const existingToken = getAuthToken();

    try {
      if (existingToken) {
        // Try getting user profile with existing access token
        const res = await authApi.me();
        setUser(res.data);
      } else {
        // Attempt silent cookie refresh
        const refreshRes = await authApi.refresh();
        setAuthToken(refreshRes.data.access_token);
        setUser(refreshRes.data.user);
      }
    } catch {
      setAuthToken(null);
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    initAuth();
  }, []);

  const loginWithPassword = async (email: string, password: string): Promise<AuthResponse> => {
    const res = await authApi.login({ email, password });
    setAuthToken(res.data.access_token);
    setUser(res.data.user);
    return res.data;
  };

  const signupWithPassword = async (
    fullName: string,
    email: string,
    password: string
  ): Promise<MessageResponse> => {
    const res = await authApi.signup({ full_name: fullName, email, password });
    return res.data;
  };

  const loginWithGoogle = async (idToken: string): Promise<AuthResponse> => {
    const res = await authApi.googleAuth(idToken);
    setAuthToken(res.data.access_token);
    setUser(res.data.user);
    return res.data;
  };

  const sendOtp = async (
    email: string,
    purpose: 'signup' | 'login' | 'password_reset' = 'login'
  ): Promise<MessageResponse> => {
    const res = await authApi.sendOtp(email, purpose);
    return res.data;
  };

  const verifyOtp = async (
    email: string,
    otp: string,
    purpose: 'signup' | 'login' | 'password_reset' = 'login',
    fullName?: string
  ): Promise<AuthResponse> => {
    const res = await authApi.verifyOtp({ email, otp, purpose, full_name: fullName });
    setAuthToken(res.data.access_token);
    setUser(res.data.user);
    return res.data;
  };

  const logout = async (): Promise<void> => {
    try {
      await authApi.logout();
    } catch (err) {
      console.warn('Logout API error:', err);
    } finally {
      setAuthToken(null);
      setUser(null);
    }
  };

  const refreshUser = async (): Promise<void> => {
    try {
      const res = await authApi.me();
      setUser(res.data);
    } catch {
      // Ignore
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        loginWithPassword,
        signupWithPassword,
        loginWithGoogle,
        sendOtp,
        verifyOtp,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
