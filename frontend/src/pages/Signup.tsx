import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { GoogleLoginButton } from '../components/auth/GoogleLoginButton';
import {
  Sparkles,
  User,
  Mail,
  Lock,
  Eye,
  EyeOff,
  ArrowRight,
  AlertCircle,
  CheckCircle2,
} from 'lucide-react';

export const Signup: React.FC = () => {
  const { signupWithPassword } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [agreeTerms, setAgreeTerms] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handleSignup = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);

    if (password !== confirmPassword) {
      setErrorMessage('Passwords do not match.');
      return;
    }

    if (password.length < 8) {
      setErrorMessage('Password must be at least 8 characters long.');
      return;
    }

    if (!agreeTerms) {
      setErrorMessage('Please accept the Terms of Service and Privacy Policy to continue.');
      return;
    }

    setIsLoading(true);

    try {
      await signupWithPassword(fullName, email, password);
      // Navigate to OTP verification screen with email and purpose='signup'
      navigate('/verify-otp', {
        state: {
          email,
          purpose: 'signup',
          fullName,
        },
      });
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Registration failed';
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
            Create your account.
          </h1>
          <p className="text-navy/60 text-xs max-w-xs mx-auto">
            Start turning data into decisions with autonomous AI analysis.
          </p>
        </div>

        {/* Card Container */}
        <div className="card p-8 bg-white shadow-card-lg border-beige/80 rounded-2xl space-y-6">
          {/* Google Sign In */}
          <GoogleLoginButton
            text="signup_with"
            onError={(err) => setErrorMessage(err)}
          />

          <div className="relative flex items-center justify-center">
            <div className="border-t border-beige w-full" />
            <span className="bg-white px-3 text-[11px] text-navy/40 uppercase tracking-wider font-semibold">
              Or register with email
            </span>
          </div>

          {/* Error Banner */}
          {errorMessage && (
            <div className="p-3 bg-coral/10 border border-coral/30 rounded-xl text-coral text-xs flex items-start gap-2 animate-fade-in">
              <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
              <span>{errorMessage}</span>
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleSignup} className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-label">Full Name</label>
              <div className="relative">
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Jane Doe"
                  className="w-full input pl-9 text-xs py-2.5"
                />
                <User className="w-4 h-4 text-navy/40 absolute left-3 top-3 pointer-events-none" />
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-label">Work Email</label>
              <div className="relative">
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="jane@company.com"
                  className="w-full input pl-9 text-xs py-2.5"
                />
                <Mail className="w-4 h-4 text-navy/40 absolute left-3 top-3 pointer-events-none" />
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-label">Password</label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Min 8 characters (letters + numbers)"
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
              <label className="text-label">Confirm Password</label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Repeat your password"
                  className="w-full input pl-9 text-xs py-2.5 font-mono"
                />
                <Lock className="w-4 h-4 text-navy/40 absolute left-3 top-3 pointer-events-none" />
              </div>
            </div>

            {/* Terms Checkbox */}
            <div className="flex items-start gap-2 pt-1">
              <input
                type="checkbox"
                id="terms"
                checked={agreeTerms}
                onChange={(e) => setAgreeTerms(e.target.checked)}
                className="mt-0.5 accent-coral cursor-pointer rounded"
              />
              <label htmlFor="terms" className="text-[11px] text-navy/70 leading-relaxed cursor-pointer">
                I agree to the{' '}
                <span className="text-navy font-semibold hover:underline">Terms of Service</span> and{' '}
                <span className="text-navy font-semibold hover:underline">Privacy Policy</span>.
              </label>
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full btn-coral justify-center text-xs py-2.5 mt-2 flex items-center gap-2 shadow-sm font-semibold"
            >
              <span>{isLoading ? 'Creating account...' : 'Create Account'}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </form>

          {/* Footer Link */}
          <div className="text-center text-xs text-navy/60 pt-2 border-t border-beige">
            Already have an account?{' '}
            <Link to="/login" className="font-semibold text-navy hover:text-coral transition-colors">
              Sign in
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};
