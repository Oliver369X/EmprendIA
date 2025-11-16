import { ExpoConfig, ConfigContext } from 'expo/config';

export default ({ config }: ConfigContext): ExpoConfig => ({
  ...config,
  name: 'EmprendIA',
  slug: 'emprend-ia',
  version: '1.0.0',
  orientation: 'portrait',
  userInterfaceStyle: 'light',
  splash: {
    resizeMode: 'contain',
    backgroundColor: '#4A90E2',
  },
  ios: {
    supportsTablet: true,
    bundleIdentifier: 'com.emprend.ia',
  },
  android: {
    adaptiveIcon: {
      backgroundColor: '#4A90E2',
    },
    package: 'com.emprend.ia',
  },
  web: {},
  extra: {
    // Variables de entorno accesibles en la app
    apiBaseUrl: process.env.API_BASE_URL || 'http://localhost:8000/api',
    enableAudio: process.env.ENABLE_AUDIO === 'true',
    enableCommunities: process.env.ENABLE_COMMUNITIES === 'true',
    enableAnalytics: process.env.ENABLE_ANALYTICS === 'true',
    eas: {
      projectId: 'your-eas-project-id',
    },
  },
});


