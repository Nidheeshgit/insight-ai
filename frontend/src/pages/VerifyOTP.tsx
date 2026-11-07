import React, { useState, useRef, useEffect } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  Sparkles,
  KeyRound,
  ArrowRight,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  Mail,
} from 'lucide-react';

export const VerifyOTP: React.FC = () => {
  const { verifyOtp, sendOtp } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const state = (location.state || {}) as {
    email?: string;
    purpose?: 'signup' | 'login' | 'password_reset';
    fullName?: string;
    cooldownSeconds?: number;
  };

  const email = state.email || '';
  const purpose = state.purpose || 'login';
  const fullName = state.fullName;

  // 6 boxes
  const [digits, setDigits] = useState<string[]>(['', '', '', '', '', '']);
  const inputRefs = useRef<(HTMLInputElement | null)[]>([]);

  const [isLoading, setIsLoading] = useState(false);
  const [isSuccess, setIsSuccess] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [cooldown, setCooldown] = useState<number>(state.cooldownSeconds || 60);

  // If no email in state, redirect to login
  useEffect(() => {
    if (!email) {
      navigate('/login', { replace: true });
    }
  }, [email, navigate]);

  // Resend cooldown timer
  useEffect(() => {
    if (cooldown <= 0) return;
    const timer = setInterval(() => {
      setCooldown((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, [cooldown]);

  // Focus first input box on mount
  useEffect(() => {
    inputRefs.current[0]?.focus();
  }, []);

  // Mask email for privacy
  const maskEmail = (str: string) => {
    if (!str.includes('@')) return str;
    const [name, domain] = str.split('@');
    if (name.length <= 2) return `${name[0]}***@${domain}`;
    return `${name.slice(0, 2)}***${name.slice(-1)}@${domain}`;
  };

  const handleDigitChange = (index: number, value: string) => {
    const char = value.replace(/\D/g, '').slice(-1); // Only keep single digit
    const newDigits = [...digits];
    newDigits[index] = char;
    setDigits(newDigits);
    setErrorMessage(null);

    // Auto-advance focus to next box
    if (char && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }

    // Auto-submit when all 6 digits are entered
    if (char && index === 5 && newDigits.every((d) => d !== '')) {
      submitCode(newDigits.join(''));
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Backspace' && !digits[index] && index > 0) {
      // Focus previous input on backspace if current is empty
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

    // Focus on next empty box or the last box
    const nextIndex = Math.min(pasted.length, 5);
    inputRefs.current[nextIndex]?.focus();

    if (pasted.length === 6) {
      submitCode(pasted);
    }
  };

  const submitCode = async (otpCode?: string) => {
    const otp = otpCode || digits.join('');
    if (otp.length < 6) {
      setErrorMessage('Please enter the full 6-digit code.');
      return;
    }

    setIsLoading(true);
    setErrorMessage(null);

    try {
      await verifyOtp(email, otp, purpose, fullName);
      setIsSuccess(true);
      setTimeout(() => {
        navigate('/dashboard', { replace: true });
      }, 1000);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Invalid code';
      setErrorMessage(msg);
      setIsLoading(false);
    }
  };

  const handleResend = async () => {
    if (cooldown > 0 || isLoading) return;
    setIsLoading(true);
    setErrorMessage(null);

    try {
      const res = await sendOtp(email, purpose);
      setCooldown(res.cooldown_seconds || 60);
      setDigits(['', '', '', '', '', '']);
      inputRefs.current[0]?.focus();
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Failed to resend code';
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
            Verify your email.
          </h1>
          <p className="text-navy/60 text-xs max-w-xs mx-auto">
            We sent a six-digit verification code to <br />
            <strong className="text-navy font-semibold">{maskEmail(email)}</strong>
          </p>
        </div>

        {/* Card Container */}
        <div className="card p-8 bg-white shadow-card-lg border-beige/80 rounded-2xl space-y-6">
          {/* Success State */}
          {isSuccess ? (
            <div className="py-8 text-center space-y-3 animate-fade-in">
              <div className="w-14 h-14 bg-forest/10 text-forest rounded-full flex items-center justify-center mx-auto">
                <CheckCircle2 className="w-8 h-8" />
              </div>
              <h3 className="font-bold text-base text-navy">Verification Successful</h3>
              <p className="text-xs text-navy/60">Redirecting to your analytics workspace...</p>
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

              {/* 6 Digit Inputs */}
              <div className="flex justify-between items-center gap-2 sm:gap-3 py-2">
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
                    className={`w-12 h-14 text-center text-xl font-bold font-mono rounded-xl border transition-all focus:outline-none ${
                      digit
                        ? 'border-navy bg-navy/5 text-navy ring-2 ring-navy/10'
                        : 'border-beige bg-white text-navy focus:border-coral focus:ring-2 focus:ring-coral/20'
                    }`}
                  />
                ))}
              </div>

              {/* Submit Button */}
              <button
                type="button"
                onClick={() => submitCode()}
                disabled={isLoading || digits.some((d) => !d)}
                className="w-full btn-coral justify-center text-xs py-2.5 flex items-center gap-2 shadow-sm font-semibold"
              >
                <span>{isLoading ? 'Verifying Code...' : 'Verify Code'}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>

              {/* Resend Countdown */}
              <div className="text-center pt-2 border-t border-beige">
                {cooldown > 0 ? (
                  <span className="text-xs text-navy/40">
                    Resend code in <strong className="text-navy font-semibold">{cooldown}s</strong>
                  </span>
                ) : (
                  <button
                    type="button"
                    onClick={handleResend}
                    disabled={isLoading}
                    className="text-xs font-semibold text-coral hover:underline inline-flex items-center gap-1.5"
                  >
                    <RefreshCw className="w-3 h-3" />
                    <span>Resend verification code</span>
                  </button>
                )}
              </div>
            </>
          )}

          {/* Back to Login Link */}
          <div className="text-center text-xs text-navy/50">
            Wrong email address?{' '}
            <Link to="/login" className="font-semibold text-navy hover:text-coral transition-colors">
              Sign in with another email
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
