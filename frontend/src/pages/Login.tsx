import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { GoogleLoginButton } from '../components/auth/GoogleLoginButton';
import {
  Sparkles,
  Eye,
  EyeOff,
  Mail,
  Lock,
  ArrowRight,
  AlertCircle,
  KeyRound,
} from 'lucide-react';

export const Login: React.FC = () => {
  const { loginWithPassword, sendOtp } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [authMode, setAuthMode] = useState<'password' | 'otp'>('password');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const from = (location.state as { from?: { pathname: string } })?.from?.pathname || '/dashboard';

  const handlePasswordLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) return;

    setIsLoading(true);
    setErrorMessage(null);

    try {
      await loginWithPassword(email, password);
      navigate(from, { replace: true });
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Login failed';
      setErrorMessage(msg);
      // If error is about email verification, allow easy redirect to OTP verification
      if (msg.toLowerCase().includes('verify your email')) {
        navigate('/verify-otp', { state: { email, purpose: 'signup' } });
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendOtpLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) return;

    setIsLoading(true);
    setErrorMessage(null);

    try {
      const res = await sendOtp(email, 'login');
      navigate('/verify-otp', {
        state: {
          email,
          purpose: 'login',
          cooldownSeconds: res.cooldown_seconds || 60,
        },
      });
    } catch (err: unknown) {
      setErrorMessage(err instanceof Error ? err.message : 'Failed to send OTP code');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-ivory flex flex-col justify-center items-center p-6 selection:bg-coral/20">
      <div className="w-full max-w-md space-y-8 animate-fade-in">
        {/* Brand Header */}
        <div className="text-center space-y-2">
          <Link to="/" className="inline-flex items-center gap-2.5 group">
            <div className="w-10 h-10 rounded-xl bg-coral flex items-center justify-center text-white font-bold shadow-md shadow-coral/30 group-hover:scale-105 transition-transform">
              <Sparkles className="w-5 h-5" />
            </div>
            <span className="font-extrabold tracking-tight text-2xl text-navy">
              INSIGHT <span className="text-coral">AI</span>
            </span>
          </Link>
          <h1 className="heading-lg text-navy text-2xl font-bold tracking-tight mt-4">
            Welcome back.
          </h1>
          <p className="text-navy/60 text-xs max-w-xs mx-auto">
            Your data insights are waiting. Sign in to your analytics workspace.
          </p>
        </div>

        {/* Card Container */}
        <div className="card p-8 bg-white shadow-card-lg border-beige/80 rounded-2xl space-y-6">
          {/* Google Sign In */}
          <GoogleLoginButton
            text="continue_with"
            onError={(err) => setErrorMessage(err)}
          />

          <div className="relative flex items-center justify-center">
            <div className="border-t border-beige w-full" />
            <span className="bg-white px-3 text-[11px] text-navy/40 uppercase tracking-wider font-semibold">
              Or continue with
            </span>
          </div>

          {/* Mode Switcher Tabs */}
          <div className="flex bg-beige/30 p-1 rounded-xl">
            <button
              type="button"
              onClick={() => {
                setAuthMode('password');
                setErrorMessage(null);
              }}
              className={`flex-1 py-1.5 text-xs font-semibold rounded-lg transition-all ${
                authMode === 'password'
                  ? 'bg-white text-navy shadow-sm'
                  : 'text-navy/60 hover:text-navy'
              }`}
            >
              Password
            </button>
            <button
              type="button"
              onClick={() => {
                setAuthMode('otp');
                setErrorMessage(null);
              }}
              className={`flex-1 py-1.5 text-xs font-semibold rounded-lg transition-all ${
                authMode === 'otp'
                  ? 'bg-white text-navy shadow-sm'
                  : 'text-navy/60 hover:text-navy'
              }`}
            >
              Email OTP
            </button>
          </div>

          {/* Error Banner */}
          {errorMessage && (
            <div className="p-3 bg-coral/10 border border-coral/30 rounded-xl text-coral text-xs flex items-start gap-2 animate-fade-in">
              <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
              <span>{errorMessage}</span>
            </div>
          )}

          {/* Form */}
          {authMode === 'password' ? (
            <form onSubmit={handlePasswordLogin} className="space-y-4">
              <div className="space-y-1.5">
                <label className="text-label">Email Address</label>
                <div className="relative">
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="name@company.com"
                    className="w-full input pl-9 text-xs py-2.5"
                  />
                  <Mail className="w-4 h-4 text-navy/40 absolute left-3 top-3 pointer-events-none" />
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="flex justify-between items-center">
                  <label className="text-label">Password</label>
                  <Link
                    to="/forgot-password"
                    className="text-[11px] font-semibold text-coral hover:underline"
                  >
                    Forgot password?
                  </Link>
                </div>
                <div className="relative">
                  <input
                    type={showPassword ? 'text' : 'password'}
                    required
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="••••••••"
                    className="w-full input pl-9 pr-9 text-xs py-2.5 font-mono"
                  />
                  <Lock className="w-4 h-4 text-navy/40 absolute left-3 top-3 pointer-events-none" />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-2.5 text-navy/40 hover:text-navy transition-colors"
                  >
                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="w-full btn-coral justify-center text-xs py-2.5 mt-2 flex items-center gap-2 shadow-sm font-semibold"
              >
                <span>{isLoading ? 'Signing in...' : 'Sign In'}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </form>
          ) : (
            <form onSubmit={handleSendOtpLogin} className="space-y-4">
              <div className="space-y-1.5">
                <label className="text-label">Email Address</label>
                <div className="relative">
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="name@company.com"
                    className="w-full input pl-9 text-xs py-2.5"
                  />
                  <Mail className="w-4 h-4 text-navy/40 absolute left-3 top-3 pointer-events-none" />
                </div>
                <p className="text-[11px] text-navy/50 mt-1">
                  We will send a cryptographically secure 6-digit code to your inbox.
                </p>
              </div>

              <button
                type="submit"
                disabled={isLoading || !email}
                className="w-full btn-coral justify-center text-xs py-2.5 mt-2 flex items-center gap-2 shadow-sm font-semibold"
              >
                <span>{isLoading ? 'Sending Code...' : 'Send Verification Code'}</span>
                <KeyRound className="w-3.5 h-3.5" />
              </button>
            </form>
          )}

          {/* Footer Link */}
          <div className="text-center text-xs text-navy/60 pt-2 border-t border-beige">
            Don't have an account?{' '}
            <Link to="/signup" className="font-semibold text-navy hover:text-coral transition-colors">
              Create an account
            </Link>
          </div>
        </div>

        {/* Brand Tagline */}
        <div className="text-center text-[11px] text-navy/40">
          INSIGHT AI &bull; Two colors do 90% of the work. One unexpected color does the other 10%.
        </div>
      </div>
    </div>
  );
};
