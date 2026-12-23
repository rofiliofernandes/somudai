// jest.mock calls are hoisted above these imports.
import { Platform } from 'react-native';
import * as Linking from 'expo-linking';
import { authCallbackUrl, isValidEmail } from './emailSignIn';

jest.mock('./supabase', () => ({ supabase: {} }));
jest.mock('expo-linking', () => ({
  createURL: jest.fn((path: string, opts?: { scheme?: string }) => `${opts?.scheme ?? 'exp'}://${path}`),
  parse: jest.fn(),
}));


it('sends installed apps back to somudai://auth-callback', () => {
  expect(Platform.OS).not.toBe('web');
  expect(authCallbackUrl()).toBe('somudai://auth-callback');
  expect(Linking.createURL).toHaveBeenCalledWith('auth-callback', { scheme: 'somudai' });
});

it('checks email shape', () => {
  expect(isValidEmail(' asha@example.com ')).toBe(true);
  expect(isValidEmail('asha@')).toBe(false);
});
