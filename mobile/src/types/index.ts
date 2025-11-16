// ==========================================
// TIPOS DE LA APLICACIÓN
// ==========================================

// Auth Types
export interface User {
  id: string;
  phone: string;
  email?: string;
  full_name: string;
  created_at: string;
  role: 'entrepreneur' | 'admin' | 'mentor';
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface LoginCredentials {
  phone: string;
  password: string;
}

export interface RegisterData {
  phone: string;
  password: string;
  email?: string;
  full_name: string;
}

// Entrepreneur Types
export interface Entrepreneur {
  id: string;
  user_id: string;
  age?: number;
  gender?: string;
  zone?: string;
  business_stage?: string;
  business_type?: string;
  monthly_income?: number;
  has_business: boolean;
  created_at: string;
}

export interface EnterpriseProfile {
  id: string;
  entrepreneur_id: string;
  name: string;
  description?: string;
  business_type?: string;
  start_date?: string;
  monthly_revenue?: number;
  created_at: string;
}

// Conversation Types
export interface Message {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  agent_type?: string;
  metadata?: Record<string, any>;
  created_at: string;
}

export interface Conversation {
  id: string;
  entrepreneur_id: string;
  title?: string;
  agent_type: string;
  status: 'active' | 'archived' | 'deleted';
  created_at: string;
  updated_at: string;
  messages?: Message[];
}

// Query Types
export interface QueryRequest {
  query: string;
  entrepreneur_id: string;
  conversation_id?: string;
}

export interface QueryResponse {
  response: string;
  agent_type: string;
  conversation_id: string;
  suggestions?: string[];
  metadata?: Record<string, any>;
}

export interface QueryHistoryItem {
  id: string;
  entrepreneur_id: string;
  query: string;
  response: string;
  agent_type: string;
  rating?: number;
  created_at: string;
}

// Community Types
export interface Community {
  id: string;
  name: string;
  description?: string;
  category?: string;
  member_count: number;
  created_at: string;
}

export interface CommunityPost {
  id: string;
  community_id: string;
  author_id: string;
  author_name: string;
  content: string;
  likes_count: number;
  comments_count: number;
  created_at: string;
}

// Financial Types
export interface FinancialTransaction {
  id: string;
  entrepreneur_id: string;
  type: 'income' | 'expense' | 'investment';
  amount: number;
  category: string;
  description?: string;
  date: string;
  created_at: string;
}

export interface FinancialSummary {
  total_income: number;
  total_expenses: number;
  net_profit: number;
  average_daily_income: number;
  trend: 'up' | 'down' | 'stable';
}

// API Response Types
export interface ApiResponse<T> {
  data: T;
  message?: string;
  status: 'success' | 'error';
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// Error Types
export interface ApiError {
  message: string;
  detail?: string;
  status_code: number;
}

// Navigation Types
export type RootStackParamList = {
  Main: undefined;
  Auth: undefined;
  Onboarding: undefined;
  Chat: { conversationId?: string; agentType?: string };
  Profile: { entrepreneurId?: string };
  Community: { communityId?: string };
};

export type MainTabParamList = {
  Home: undefined;
  Chat: undefined;
  Communities: undefined;
  History: undefined;
  Profile: undefined;
};


