import axios, { AxiosInstance, AxiosError } from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import env from '../config/env';
import type {
  User,
  AuthResponse,
  LoginCredentials,
  RegisterData,
  Entrepreneur,
  EnterpriseProfile,
  Conversation,
  Message,
  QueryRequest,
  QueryResponse,
  QueryHistoryItem,
  Community,
  CommunityPost,
  FinancialTransaction,
  FinancialSummary,
  PaginatedResponse,
  ApiError,
} from '../types';

// ==========================================
// CONFIGURACIÓN DE AXIOS
// ==========================================

const api: AxiosInstance = axios.create({
  baseURL: env.apiBaseUrl,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para agregar token
api.interceptors.request.use(
  async (config) => {
    const token = await AsyncStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Interceptor para manejar errores
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ApiError>) => {
    if (error.response?.status === 401) {
      // Token expirado o inválido
      await AsyncStorage.removeItem('auth_token');
      // Aquí podrías redirigir al login
    }
    return Promise.reject(error);
  }
);

// ==========================================
// CONTEXT PARA ESTADO GLOBAL
// ==========================================

interface APIContextType {
  user: User | null;
  setUser: (user: User | null) => void;
  loading: boolean;
  setLoading: (loading: boolean) => void;
  entrepreneur: Entrepreneur | null;
  setEntrepreneur: (entrepreneur: Entrepreneur | null) => void;
}

const APIContext = createContext<APIContextType | undefined>(undefined);

export const APIProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [entrepreneur, setEntrepreneur] = useState<Entrepreneur | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadUser();
  }, []);

  const loadUser = async () => {
    try {
      const token = await AsyncStorage.getItem('auth_token');
      if (token) {
        const userData = await authAPI.getMe();
        setUser(userData);
        
        // Cargar perfil de emprendedor si existe
        try {
          const entrepreneurData = await profileAPI.getProfile(userData.id);
          setEntrepreneur(entrepreneurData);
        } catch (error) {
          console.log('No hay perfil de emprendedor aún');
        }
      }
    } catch (error) {
      console.log('No hay usuario logueado', error);
    }
  };

  return (
    <APIContext.Provider
      value={{ user, setUser, loading, setLoading, entrepreneur, setEntrepreneur }}
    >
      {children}
    </APIContext.Provider>
  );
};

export const useAPI = () => {
  const context = useContext(APIContext);
  if (!context) {
    throw new Error('useAPI debe usarse dentro de APIProvider');
  }
  return context;
};

// ==========================================
// API METHODS - AUTENTICACIÓN
// ==========================================

export const authAPI = {
  /**
   * Registrar nuevo usuario
   */
  register: async (data: RegisterData): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>('/auth/register', {
      phone: data.phone,
      password: data.password,
      email: data.email,
      full_name: data.full_name,
    });
    const { access_token } = response.data;
    await AsyncStorage.setItem('auth_token', access_token);
    return response.data;
  },

  /**
   * Iniciar sesión
   */
  login: async (credentials: LoginCredentials): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>('/auth/login', credentials);
    const { access_token } = response.data;
    await AsyncStorage.setItem('auth_token', access_token);
    return response.data;
  },

  /**
   * Cerrar sesión
   */
  logout: async (): Promise<void> => {
    await AsyncStorage.removeItem('auth_token');
  },

  /**
   * Obtener información del usuario actual
   */
  getMe: async (): Promise<User> => {
    const response = await api.get<User>('/auth/me');
    return response.data;
  },

  /**
   * Verificar código OTP (para autenticación por SMS)
   */
  verifyOTP: async (phone: string, code: string): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>('/auth/verify-otp', {
      phone,
      code,
    });
    const { access_token } = response.data;
    await AsyncStorage.setItem('auth_token', access_token);
    return response.data;
  },

  /**
   * Solicitar código OTP
   */
  requestOTP: async (phone: string): Promise<{ message: string }> => {
    const response = await api.post<{ message: string }>('/auth/request-otp', {
      phone,
    });
    return response.data;
  },
};

// ==========================================
// API METHODS - PERFIL
// ==========================================

export const profileAPI = {
  /**
   * Obtener perfil de emprendedor
   */
  getProfile: async (entrepreneurId: string): Promise<Entrepreneur> => {
    const response = await api.get<Entrepreneur>(
      `/entrepreneurs/${entrepreneurId}/profile`
    );
    return response.data;
  },

  /**
   * Actualizar perfil de emprendedor
   */
  updateProfile: async (
    entrepreneurId: string,
    data: Partial<Entrepreneur>
  ): Promise<Entrepreneur> => {
    const response = await api.put<Entrepreneur>(
      `/entrepreneurs/${entrepreneurId}/profile`,
      data
    );
    return response.data;
  },

  /**
   * Crear perfil de emprendedor
   */
  createProfile: async (
    userId: string,
    data: Partial<Entrepreneur>
  ): Promise<Entrepreneur> => {
    const response = await api.post<Entrepreneur>('/entrepreneurs', {
      user_id: userId,
      ...data,
    });
    return response.data;
  },

  /**
   * Obtener emprendimientos del usuario
   */
  getEnterprises: async (entrepreneurId: string): Promise<EnterpriseProfile[]> => {
    const response = await api.get<EnterpriseProfile[]>(
      `/entrepreneurs/${entrepreneurId}/enterprises`
    );
    return response.data;
  },

  /**
   * Crear nuevo emprendimiento
   */
  createEnterprise: async (
    entrepreneurId: string,
    data: Partial<EnterpriseProfile>
  ): Promise<EnterpriseProfile> => {
    const response = await api.post<EnterpriseProfile>(
      `/entrepreneurs/${entrepreneurId}/enterprises`,
      data
    );
    return response.data;
  },
};

// ==========================================
// API METHODS - CONVERSACIONES Y CHAT
// ==========================================

export const conversationAPI = {
  /**
   * Crear nueva conversación
   */
  createConversation: async (
    entrepreneurId: string,
    agentType: string,
    title?: string
  ): Promise<Conversation> => {
    const response = await api.post<Conversation>('/conversations', {
      entrepreneur_id: entrepreneurId,
      agent_type: agentType,
      title,
    });
    return response.data;
  },

  /**
   * Obtener conversaciones del usuario
   */
  getConversations: async (
    entrepreneurId: string,
    status?: 'active' | 'archived'
  ): Promise<Conversation[]> => {
    const params = new URLSearchParams();
    params.append('entrepreneur_id', entrepreneurId);
    if (status) params.append('status', status);

    const response = await api.get<Conversation[]>(
      `/conversations?${params.toString()}`
    );
    return response.data;
  },

  /**
   * Obtener una conversación específica
   */
  getConversation: async (conversationId: string): Promise<Conversation> => {
    const response = await api.get<Conversation>(`/conversations/${conversationId}`);
    return response.data;
  },

  /**
   * Obtener mensajes de una conversación
   */
  getMessages: async (
    conversationId: string,
    limit = 50,
    offset = 0
  ): Promise<PaginatedResponse<Message>> => {
    const response = await api.get<PaginatedResponse<Message>>(
      `/conversations/${conversationId}/messages?limit=${limit}&offset=${offset}`
    );
    return response.data;
  },

  /**
   * Enviar mensaje en una conversación
   */
  sendMessage: async (
    conversationId: string,
    content: string
  ): Promise<Message> => {
    const response = await api.post<Message>(
      `/conversations/${conversationId}/messages`,
      { content }
    );
    return response.data;
  },

  /**
   * Archivar conversación
   */
  archiveConversation: async (conversationId: string): Promise<void> => {
    await api.patch(`/conversations/${conversationId}`, { status: 'archived' });
  },

  /**
   * Eliminar conversación
   */
  deleteConversation: async (conversationId: string): Promise<void> => {
    await api.delete(`/conversations/${conversationId}`);
  },
};

// ==========================================
// API METHODS - QUERIES (CHAT CON AGENTES)
// ==========================================

export const queryAPI = {
  /**
   * Enviar consulta al sistema de agentes
   */
  sendQuery: async (request: QueryRequest): Promise<QueryResponse> => {
    const response = await api.post<QueryResponse>('/query', request);
    return response.data;
  },

  /**
   * Obtener historial de consultas
   */
  getHistory: async (
    entrepreneurId: string,
    limit = 20,
    offset = 0
  ): Promise<PaginatedResponse<QueryHistoryItem>> => {
    const response = await api.get<PaginatedResponse<QueryHistoryItem>>(
      `/history/${entrepreneurId}?limit=${limit}&offset=${offset}`
    );
    return response.data;
  },

  /**
   * Calificar una respuesta
   */
  rateResponse: async (
    queryId: string,
    rating: number
  ): Promise<{ message: string }> => {
    const response = await api.post<{ message: string }>(
      `/history/${queryId}/rate`,
      { rating }
    );
    return response.data;
  },
};

// ==========================================
// API METHODS - COMUNIDAD
// ==========================================

export const communityAPI = {
  /**
   * Obtener lista de comunidades
   */
  getCommunities: async (): Promise<Community[]> => {
    const response = await api.get<Community[]>('/communities');
    return response.data;
  },

  /**
   * Unirse a una comunidad
   */
  joinCommunity: async (
    communityId: string,
    entrepreneurId: string
  ): Promise<{ message: string }> => {
    const response = await api.post<{ message: string }>(
      `/communities/${communityId}/join`,
      { entrepreneur_id: entrepreneurId }
    );
    return response.data;
  },

  /**
   * Salir de una comunidad
   */
  leaveCommunity: async (
    communityId: string,
    entrepreneurId: string
  ): Promise<void> => {
    await api.post(`/communities/${communityId}/leave`, {
      entrepreneur_id: entrepreneurId,
    });
  },

  /**
   * Obtener posts de una comunidad
   */
  getCommunityPosts: async (
    communityId: string,
    limit = 20,
    offset = 0
  ): Promise<PaginatedResponse<CommunityPost>> => {
    const response = await api.get<PaginatedResponse<CommunityPost>>(
      `/communities/${communityId}/posts?limit=${limit}&offset=${offset}`
    );
    return response.data;
  },

  /**
   * Crear post en comunidad
   */
  createPost: async (
    communityId: string,
    content: string
  ): Promise<CommunityPost> => {
    const response = await api.post<CommunityPost>(
      `/communities/${communityId}/posts`,
      { content }
    );
    return response.data;
  },

  /**
   * Dar like a un post
   */
  likePost: async (postId: string): Promise<void> => {
    await api.post(`/posts/${postId}/like`);
  },
};

// ==========================================
// API METHODS - FINANZAS
// ==========================================

export const financialAPI = {
  /**
   * Registrar transacción financiera
   */
  createTransaction: async (
    entrepreneurId: string,
    data: Omit<FinancialTransaction, 'id' | 'entrepreneur_id' | 'created_at'>
  ): Promise<FinancialTransaction> => {
    const response = await api.post<FinancialTransaction>(
      `/entrepreneurs/${entrepreneurId}/transactions`,
      data
    );
    return response.data;
  },

  /**
   * Obtener transacciones
   */
  getTransactions: async (
    entrepreneurId: string,
    startDate?: string,
    endDate?: string,
    type?: 'income' | 'expense' | 'investment'
  ): Promise<FinancialTransaction[]> => {
    const params = new URLSearchParams();
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    if (type) params.append('type', type);

    const response = await api.get<FinancialTransaction[]>(
      `/entrepreneurs/${entrepreneurId}/transactions?${params.toString()}`
    );
    return response.data;
  },

  /**
   * Obtener resumen financiero
   */
  getSummary: async (
    entrepreneurId: string,
    period: 'week' | 'month' | 'year' = 'month'
  ): Promise<FinancialSummary> => {
    const response = await api.get<FinancialSummary>(
      `/entrepreneurs/${entrepreneurId}/financial-summary?period=${period}`
    );
    return response.data;
  },

  /**
   * Eliminar transacción
   */
  deleteTransaction: async (transactionId: string): Promise<void> => {
    await api.delete(`/transactions/${transactionId}`);
  },
};

// ==========================================
// API METHODS - AUDIO
// ==========================================

export const audioAPI = {
  /**
   * Convertir texto a voz
   */
  textToSpeech: async (text: string, voiceId?: string): Promise<Blob> => {
    const response = await api.post(
      '/audio/text-to-speech',
      { text, voice_id: voiceId },
      { responseType: 'blob' }
    );
    return response.data;
  },

  /**
   * Enviar consulta y recibir respuesta en audio
   */
  queryWithAudio: async (
    text: string,
    entrepreneurId: string
  ): Promise<Blob> => {
    const response = await api.post(
      '/audio/query-with-audio',
      {
        text,
        entrepreneur_id: entrepreneurId,
        return_audio: true,
      },
      { responseType: 'blob' }
    );
    return response.data;
  },

  /**
   * Transcribir audio a texto (si implementas Whisper en backend)
   */
  speechToText: async (audioBlob: Blob): Promise<{ text: string }> => {
    const formData = new FormData();
    formData.append('audio', audioBlob);

    const response = await api.post<{ text: string }>(
      '/audio/speech-to-text',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  },
};

// ==========================================
// EXPORT PRINCIPAL
// ==========================================

export default api;

