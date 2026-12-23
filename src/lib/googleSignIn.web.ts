import { supabase } from './supabase';

/** Web Google sign-in: Supabase's OAuth redirect, landing back on /auth-callback. */
export async function signInWithGoogle(): Promise<boolean> {
  const { error } = await supabase.auth.signInWithOAuth({
    provider: 'google',
    options: { redirectTo: `${window.location.origin}/auth-callback` },
  });
  if (error) throw error;
  return true; // The browser is navigating away to Google.
}

export async function signOutOfGoogle(): Promise<void> {}

// Same rule as on phones: no Google client ID in the build, no Google button.
export const isGoogleSignInAvailable = !!process.env.EXPO_PUBLIC_GOOGLE_WEB_CLIENT_ID;
