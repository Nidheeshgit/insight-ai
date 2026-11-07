import React, { useEffect, useRef, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useNavigate } from 'react-router-dom';

interface GoogleLoginButtonProps {
  onSuccess?: () => void;
  onError?: (err: string) => void;
  text?: 'signin_with' | 'signup_with' | 'continue_with';
}

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (config: {
            client_id: string;
            callback: (response: { credential: string }) => void;
            auto_select?: boolean;
            cancel_on_tap_outside?: boolean;
          }) => void;
          renderButton: (
            parent: HTMLElement,
            options: {
              type?: 'standard' | 'icon';
              theme?: 'outline' | 'filled_blue' | 'filled_black';
              size?: 'large' | 'medium' | 'small';
              text?: string;
              shape?: 'rectangular' | 'pill' | 'circle' | 'square';
              logo_alignment?: 'left' | 'center';
              width?: number | string;
            }
          ) => void;
          prompt: () => void;
        };
      };
    };
  }
}

export const GoogleLoginButton: React.FC<GoogleLoginButtonProps> = ({
  onSuccess,
  onError,
  text = 'continue_with',
}) => {
  const { loginWithGoogle } = useAuth();
  const navigate = useNavigate();
  const buttonRef = useRef<HTMLDivElement>(null);
  const [scriptLoaded, setScriptLoaded] = useState(false);
  const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';

  useEffect(() => {
    // Dynamically inject official Google Identity script if not present
    if (window.google?.accounts?.id) {
      setScriptLoaded(true);
      return;
    }

    const script = document.createElement('script');
    script.src = 'https://accounts.google.com/gsi/client';
    script.async = true;
    script.defer = true;
    script.onload = () => setScriptLoaded(true);
    script.onerror = () => {
      console.warn('Google Identity script failed to load.');
    };
    document.body.appendChild(script);

    return () => {
      // Keep script cached in document
    };
  }, []);

  useEffect(() => {
    if (!scriptLoaded || !buttonRef.current) return;

    if (!clientId) {
      // If client ID is not configured, we render a simulated fallback trigger
      return;
    }

    try {
      window.google?.accounts.id.initialize({
        client_id: clientId,
        callback: async (response) => {
          if (!response.credential) {
            onError?.('Google authentication returned no credentials.');
            return;
          }
          try {
            await loginWithGoogle(response.credential);
            onSuccess?.();
            navigate('/dashboard');
          } catch (err: unknown) {
            const msg = err instanceof Error ? err.message : 'Google authentication failed.';
            onError?.(msg);
          }
        },
      });

      if (buttonRef.current) {
        buttonRef.current.innerHTML = '';
        const parentWidth = buttonRef.current.clientWidth || 380;
        const buttonWidth = Math.max(200, Math.min(parentWidth, 400));
        window.google?.accounts.id.renderButton(buttonRef.current, {
          theme: 'outline',
          size: 'large',
          text,
          shape: 'rectangular',
          width: buttonWidth,
          logo_alignment: 'left',
        });
      }
    } catch (err) {
      console.error('Google button render error:', err);
    }
  }, [scriptLoaded, clientId, text, loginWithGoogle, onSuccess, onError, navigate]);

  // Fallback styled button if Google client ID is not set yet in environment
  const handleFallbackClick = () => {
    if (!clientId) {
      onError?.(
        'Google Client ID is not configured in frontend/.env (VITE_GOOGLE_CLIENT_ID). Please configure Google credentials or use Email / OTP login.'
      );
      return;
    }
    window.google?.accounts.id.prompt();
  };

  return (
    <div className="w-full">
      {clientId ? (
        <div ref={buttonRef} className="w-full min-h-[44px] flex justify-center" />
      ) : (
        <button
          type="button"
          onClick={handleFallbackClick}
          className="w-full flex items-center justify-center gap-3 py-2.5 px-4 bg-white hover:bg-beige/20 text-navy font-semibold text-xs border border-beige rounded-xl transition-all shadow-sm hover:border-navy/30"
        >
          <svg className="w-4 h-4" viewBox="0 0 24 24">
            <path
              fill="#4285F4"
              d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
            />
            <path
              fill="#34A853"
              d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
            />
            <path
              fill="#FBBC05"
              d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"
            />
            <path
              fill="#EA4335"
              d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"
            />
          </svg>
          <span>Continue with Google</span>
        </button>
      )}
    </div>
  );
};
