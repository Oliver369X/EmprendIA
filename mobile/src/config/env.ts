import Constants from 'expo-constants';

interface EnvConfig {
  apiBaseUrl: string;
  enableAudio: boolean;
  enableCommunities: boolean;
  enableAnalytics: boolean;
}

const getEnvVars = (): EnvConfig => {
  const extra = Constants.expoConfig?.extra || {};

  // Para desarrollo, usar localhost según la plataforma
  const defaultApiUrl = __DEV__
    ? 'http://localhost:8000/api'
    : 'https://tu-backend.onrender.com/api';

  return {
    apiBaseUrl: extra.apiBaseUrl || defaultApiUrl,
    enableAudio: extra.enableAudio ?? true,
    enableCommunities: extra.enableCommunities ?? true,
    enableAnalytics: extra.enableAnalytics ?? false,
  };
};

export default getEnvVars();


