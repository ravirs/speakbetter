import axios from 'axios';
import { Platform } from 'react-native';

const baseURL = __DEV__ 
  ? Platform.OS === 'ios' ? 'http://localhost:8000' : 'http://127.0.0.1:8000'
  : 'https://speakbetter-wp9c.onrender.com';

const api = axios.create({
  baseURL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface HighlightedSegment {
  text: string;
  isFiller: boolean;
}

export interface AnalysisResult {
  overall_score: number;
  wpm: number;
  vocabulary_score: number;
  total_fillers: number;
  filler_rate: number;
  total_words: number;
  wpm_assessment: string;
  filler_counts: Record<string, number>;
  highlighted_segments: HighlightedSegment[];
}

export const APIService = {
  // --- Speech Analysis ---
  analyzeText: async (text: string, durationSeconds: number, notes: string = ''): Promise<AnalysisResult> => {
    const response = await api.post('/api/speech/analyze-text', { text, duration_seconds: durationSeconds, notes });
    return response.data;
  },

  analyzeAudio: async (audioUri: string, notes: string = ''): Promise<AnalysisResult> => {
    const formData = new FormData();
    const ext = audioUri.split('.').pop() || 'wav';
    const filename = audioUri.split('/').pop() || `recording.${ext}`;
    const mimeType = ext === 'm4a' ? 'audio/m4a' : (ext === 'caf' ? 'audio/x-caf' : 'audio/wav');
    
    if (Platform.OS === 'web') {
      const response = await fetch(audioUri);
      const blob = await response.blob();
      formData.append('audio', blob, filename);
    } else {
      formData.append('audio', { uri: audioUri, name: filename, type: mimeType } as any);
    }
    
    formData.append('notes', notes);
    const response = await api.post('/api/speech/analyze', formData, { headers: { 'Content-Type': 'multipart/form-data' } });
    return response.data;
  },

  // --- Sessions ---
  fetchSessions: async (limit: number = 50, offset: number = 0) => {
    const response = await api.get(`/api/sessions/?limit=${limit}&offset=${offset}`);
    return response.data;
  },
  fetchDashboardStats: async () => {
    const response = await api.get('/api/sessions/stats');
    return response.data;
  },
  fetchSession: async (id: number) => {
    const response = await api.get(`/api/sessions/${id}`);
    return response.data;
  },

  // --- Coaching ---
  fetchCoaching: async (sessionId: number) => {
    const response = await api.post(`/api/coaching/${sessionId}`);
    return response.data;
  },

  // --- Pathways ---
  fetchPathways: async () => {
    const response = await api.get('/api/pathways/');
    return response.data;
  },
  fetchPathwayDetail: async (name: string) => {
    const response = await api.get(`/api/pathways/${encodeURIComponent(name)}`);
    return response.data;
  },
  toggleProject: async (pathName: string, projectNumber: number, completed: boolean) => {
    const response = await api.put(`/api/pathways/${encodeURIComponent(pathName)}/${projectNumber}`, { completed });
    return response.data;
  },

  // --- Outlines ---
  fetchOutlines: async () => {
    const response = await api.get('/api/outlines/');
    return response.data;
  },
  createOutline: async (data: any) => {
    const response = await api.post('/api/outlines/', data);
    return response.data;
  },
  deleteOutline: async (id: number) => {
    const response = await api.delete(`/api/outlines/${id}`);
    return response.data;
  },

  // --- Meeting ---
  fetchRandomTopic: async () => {
    const response = await api.get('/api/meeting/topics?random=true');
    return response.data.topic;
  },
  fetchMeetingRoles: async () => {
    const response = await api.get('/api/meeting/roles');
    return response.data.roles;
  }
};
