import React, { useState, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authApi } from '../services/api';
import {
  Sparkles,
  Mail,
  Lock,
  ArrowRight,
  AlertCircle,
  CheckCircle2,
  KeyRound,
  Eye,
  EyeOff,
} from 'lucide-react';

export const ForgotPassword: React.FC = () => {
  const navigate = useNavigate();

  const [step, setStep] = useState<'request' | 'reset'>('request');
  const [email, setEmail] = useState('');
  const [digits, setDigits] = useState<string[]>(['', '', '', '', '', '']);
  const inputRefs = useRef<(HTMLInputElement | null)[]>([]);

  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const [isLoading, setIsLoading] = useState(false);
  const [isSuccess, setIsSuccess] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handleRequestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) return;

    setIsLoading(true);
    setErrorMessage(null);
    setMessage(null);

    try {
      const res = await authApi.forgotPassword(email);
      setMessage(res.data.message);
      setStep('reset');
    } catch (err: unknown) {
      setErrorMessage(err instanceof Error ? err.message : 'Request failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDigitChange = (index: number, value: string) => {
    const char = value.replace(/\D/g, '').slice(-1);
    const newDigits = [...digits];
    newDigits[index] = char;
    setDigits(newDigits);
    setErrorMessage(null);

    if (char && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Backspace' && !digits[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }
  };

  const handlePaste = (e: React.ClipboardEvent<HTMLInputElement>) => {
    e.preventDefault();
    const pasted = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6);
    if (!pasted) return;

    const newDigits = [...digits];
    for (let i = 0; i < 6; i++) {
      newDigits[i] = pasted[i] || '';
    }
    setDigits(newDigits);
    setErrorMessage(null);

    const nextIndex = Math.min(pasted.length, 5);
    inputRefs.current[nextIndex]?.focus();
  };

  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    const otp = digits.join('');
    if (otp.length < 6) {
      setErrorMessage('Please enter the full 6-digit verification code.');
      return;
    }

    if (newPassword !== confirmPassword) {
      setErrorMessage('Passwords do not match.');
      return;
    }

    if (newPassword.length < 8) {
      setErrorMessage('Password must be at least 8 characters long.');
      return;
    }

    setIsLoading(true);
    setErrorMessage(null);

    try {
      await authApi.resetPassword({
        email,
        otp,
        new_password: newPassword,
      });
      setIsSuccess(true);
      setTimeout(() => {
        navigate('/login', { replace: true });
      }, 1500);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Password reset failed';
      setErrorMessage(msg);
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
            Reset password.
          </h1>
          <p className="text-navy/60 text-xs max-w-xs mx-auto">
            {step === 'request'
              ? 'Enter your email address and we will dispatch a reset code.'
              : 'Enter the code from your email and set your new password.'}
          </p>
        </div>

        {/* Card Container */}
        <div className="card p-8 bg-white shadow-card-lg border-beige/80 rounded-2xl space-y-6">
          {isSuccess ? (
            <div className="py-8 text-center space-y-3 animate-fade-in">
              <div className="w-14 h-14 bg-forest/10 text-forest rounded-full flex items-center justify-center mx-auto">
                <CheckCircle2 className="w-8 h-8" />
              </div>
              <h3 className="font-bold text-base text-navy">Password Reset Successfully</h3>
              <p className="text-xs text-navy/60">Redirecting to sign-in screen...</p>
            </div>
          ) : (
            <>
              {/* Error Banner */}
              {errorMessage && (
                <div className="p-3 bg-coral/10 border border-coral/30 rounded-xl text-coral text-xs flex items-start gap-2 animate-fade-in">
                  <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                  <span>{errorMessage}</span>
                </div>
              )}

              {/* Informative Banner */}
              {message && (
                <div className="p-3 bg-forest/10 border border-forest/30 rounded-xl text-forest text-xs flex items-start gap-2 animate-fade-in">
                  <CheckCircle2 className="w-4 h-4 flex-shrink-0 mt-0.5" />
                  <span>{message}</span>
                </div>
              )}

              {step === 'request' ? (
                <form onSubmit={handleRequestReset} className="space-y-4">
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

                  <button
                    type="submit"
                    disabled={isLoading || !email}
                    className="w-full btn-coral justify-center text-xs py-2.5 mt-2 flex items-center gap-2 shadow-sm font-semibold"
                  >
                    <span>{isLoading ? 'Sending Code...' : 'Send Reset Code'}</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </form>
              ) : (
                <form onSubmit={handleResetPassword} className="space-y-4">
                  {/* 6 Digit Inputs */}
                  <div className="space-y-1.5">
                    <label className="text-label">6-Digit Verification Code</label>
                    <div className="flex justify-between items-center gap-2 py-1">
                      {digits.map((digit, idx) => (
                        <input
                          key={idx}
                          ref={(el) => { inputRefs.current[idx] = el; }}
                          type="text"
                          inputMode="numeric"
                          maxLength={1}
                          value={digit}
                          onChange={(e) => handleDigitChange(idx, e.target.value)}
                          onKeyDown={(e) => handleKeyDown(idx, e)}
                          onPaste={idx === 0 ? handlePaste : undefined}
                          className={`w-11 h-12 text-center text-lg font-bold font-mono rounded-xl border transition-all focus:outline-none ${
                            digit
                              ? 'border-navy bg-navy/5 text-navy ring-1 ring-navy/10'
                              : 'border-beige bg-white text-navy focus:border-coral focus:ring-1 focus:ring-coral/20'
                          }`}
                        />
                      ))}
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-label">New Password</label>
                    <div className="relative">
                      <input
                        type={showPassword ? 'text' : 'password'}
                        required
                        value={newPassword}
                        onChange={(e) => setNewPassword(e.target.value)}
                        placeholder="Min 8 characters"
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

                  <div className="space-y-1.5">
                    <label className="text-label">Confirm New Password</label>
                    <div className="relative">
                      <input
                        type={showPassword ? 'text' : 'password'}
                        required
                        value={confirmPassword}
                        onChange={(e) => setConfirmPassword(e.target.value)}
                        placeholder="Repeat new password"
                        className="w-full input pl-9 text-xs py-2.5 font-mono"
                      />
                      <Lock className="w-4 h-4 text-navy/40 absolute left-3 top-3 pointer-events-none" />
                    </div>
                  </div>

                  <button
                    type="submit"
                    disabled={isLoading}
                    className="w-full btn-coral justify-center text-xs py-2.5 mt-2 flex items-center gap-2 shadow-sm font-semibold"
                  >
                    <span>{isLoading ? 'Updating password...' : 'Update Password'}</span>
                    <KeyRound className="w-3.5 h-3.5" />
                  </button>
                </form>
              )}
            </>
          )}

          {/* Footer Back Link */}
          <div className="text-center text-xs text-navy/60 pt-2 border-t border-beige">
            Remember your password?{' '}
            <Link to="/login" className="font-semibold text-navy hover:text-coral transition-colors">
              Back to sign in
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
