import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { api } from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [variant, setVariant] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('skillsprint_token'));
  const [onboardingCompleted, setOnboardingCompleted] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  const fetchCurrentUser = useCallback(async () => {
    if (!token) {
      setUser(null);
      setVariant(null);
      setIsLoading(false);
      return;
    }
    try {
      const data = await api.getMe();
      setUser(data.user);
      setVariant(data.variant);
      setOnboardingCompleted(data.onboarding_completed);
    } catch (err) {
      console.warn("Session check failed:", err.message);
      localStorage.removeItem('skillsprint_token');
      setToken(null);
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  }, [token]);

  useEffect(() => {
    fetchCurrentUser();
  }, [fetchCurrentUser]);

  const login = async (email, password) => {
    const res = await api.login({ email, password });
    localStorage.setItem('skillsprint_token', res.token);
    setToken(res.token);
    setUser(res.user);
    setVariant(res.variant);
    setOnboardingCompleted(res.onboarding_completed);
    return res;
  };

  const register = async (email, password, display_name, career_goal) => {
    const res = await api.register({ email, password, display_name, career_goal });
    localStorage.setItem('skillsprint_token', res.token);
    setToken(res.token);
    setUser(res.user);
    setVariant(res.variant);
    setOnboardingCompleted(false);
    return res;
  };

  const logout = () => {
    localStorage.removeItem('skillsprint_token');
    setToken(null);
    setUser(null);
    setVariant(null);
    setOnboardingCompleted(false);
  };

  const markOnboardingDone = () => {
    setOnboardingCompleted(true);
  };

  const updateUserProfile = useCallback((profileData) => {
    if (!profileData) return;
    setUser(prev => {
      if (!prev) return prev;
      return {
        ...prev,
        profile: {
          ...(prev.profile || {}),
          ...profileData
        }
      };
    });
  }, []);

  return (
    <AuthContext.Provider value={{
      user,
      variant,
      token,
      onboardingCompleted,
      isLoading,
      login,
      register,
      logout,
      markOnboardingDone,
      refreshUser: fetchCurrentUser,
      updateUserProfile
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
