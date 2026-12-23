import { render, screen } from '@testing-library/react-native';

jest.mock('expo-router', () => ({ useLocalSearchParams: () => ({}), router: { push: jest.fn() } }));
// The components index pulls in hooks that import the Supabase client.
jest.mock('../../lib/supabase', () => ({ supabase: {} }));
jest.mock('../../lib/emailSignIn', () => ({ isValidEmail: () => true, sendMagicLink: jest.fn() }));
jest.mock('../../lib/returnTo', () => ({ setReturnTo: jest.fn() }));
jest.mock('../PostImage', () => ({ PostImage: () => null }));
jest.mock('@expo/vector-icons', () => ({ Ionicons: () => null }));

let mockGoogleAvailable = false;
jest.mock('../../lib/googleSignIn', () => ({
  get isGoogleSignInAvailable() {
    return mockGoogleAvailable;
  },
  signInWithGoogle: jest.fn(),
}));

// eslint-disable-next-line import/first
import Welcome from '../../../app/(auth)/welcome';

function loadWelcome(googleAvailable: boolean) {
  mockGoogleAvailable = googleAvailable;
  return Welcome;
}

it('hides the Google button until Google sign-in is set up', async () => {
  const Welcome = loadWelcome(false);
  await render(<Welcome />);
  expect(screen.queryByText('Continue with Google')).toBeNull();
  expect(screen.getByText('Continue with email')).toBeTruthy();
});

it('shows it once the Google client ID is in the build', async () => {
  const Welcome = loadWelcome(true);
  await render(<Welcome />);
  expect(screen.getByText('Continue with Google')).toBeTruthy();
});
