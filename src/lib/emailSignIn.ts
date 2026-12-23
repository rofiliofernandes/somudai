import { Platform } from 'react-native';
import * as Linking from 'expo-linking';
import { supabase } from './supabase';

/**
 * Where the magic link sends people back to:
 * - web: https://<this site>/auth-callback
 * - installed app (preview/production build): somudai://auth-callback
 * - Expo Go / dev client: whatever URL Expo gives this session (exp://…)
 * Each one must be in Supabase → Auth → URL Configuration → Redirect URLs.
 */
export function authCallbackUrl(): string {
  if (Platform.OS === 'web') return `${window.location.origin}/auth-callback`;
  return Linking.createURL('auth-callback', { scheme: 'somudai' });
}

export const isValidEmail = (email: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim());

/** Plain words for a link that couldn't be sent. Never the raw error. */
export function sendLinkErrorMessage(error: unknown): string {
  const e = error as { status?: number; code?: string } | null;
  if (e?.status === 429 || e?.code === 'over_email_send_rate_limit') {
    return 'Too many links sent just now. Wait a few minutes, then try again.';
  }
  return "We couldn't send the link. Check your connection and try again.";
}

/** The web inbox for common providers, so "Check your inbox" can open it. */
export function inboxFor(email: string): { label: string; url: string } | null {
  const domain = email.trim().toLowerCase().split('@')[1] ?? '';
  if (domain === 'gmail.com' || domain === 'googlemail.com') return { label: 'Open Gmail', url: 'https://mail.google.com/' };
  if (/^(outlook|hotmail|live)\./.test(domain)) return { label: 'Open Outlook', url: 'https://outlook.live.com/mail/' };
  if (/^(yahoo|ymail)\./.test(domain)) return { label: 'Open Yahoo Mail', url: 'https://mail.yahoo.com/' };
  return null;
}

/** Send a magic link. Supabase's rate limits and CAPTCHA apply on the server. */
export async function sendMagicLink(email: string): Promise<void> {
  const { error } = await supabase.auth.signInWithOtp({
    email: email.trim().toLowerCase(),
    options: { emailRedirectTo: authCallbackUrl(), shouldCreateUser: true },
  });
  if (error) throw error;
}

/**
 * Finish sign-in from the link. With PKCE the link carries ?code=…; on the web
 * supabase-js exchanges it automatically, on phones we do it here.
 */
export async function completeSignInFromUrl(url: string): Promise<void> {
  const { queryParams } = Linking.parse(url);
  const code = typeof queryParams?.code === 'string' ? queryParams.code : null;
  const errorDescription = queryParams?.error_description;
  if (errorDescription) throw new Error(String(errorDescription));
  if (!code) return;
  const { error } = await supabase.auth.exchangeCodeForSession(code);
  if (error) throw error;
}
