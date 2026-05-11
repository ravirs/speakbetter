import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import { APIService } from '../services/api';
import { UserCheck } from 'lucide-react-native';

export default function CoachingScreen() {
  const [sessions, setSessions] = useState<any[]>([]);
  const [selectedSessionId, setSelectedSessionId] = useState<number | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    APIService.fetchSessions(10, 0).then(data => setSessions(data.sessions || []));
  }, []);

  const handleGetCoaching = async (id: number) => {
    setSelectedSessionId(id);
    setLoading(true);
    setFeedback(null);
    try {
      const data = await APIService.fetchCoaching(id);
      setFeedback(data.feedback);
    } catch (err: any) {
      Alert.alert("Error", "Could not fetch AI coaching. Make sure OPENAI_API_KEY is set in backend.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.header}>
        <UserCheck color="#4F46E5" size={32} />
        <Text style={styles.headerTitle}>AI Coaching</Text>
      </View>
      <Text style={styles.subtitle}>Select a recent session to get personalized, actionable feedback from your AI Coach.</Text>

      {/* Session Selector */}
      <View style={styles.sessionList}>
        {sessions.map((s) => (
          <TouchableOpacity 
            key={s.id} 
            style={[styles.sessionButton, selectedSessionId === s.id && styles.selectedSession]}
            onPress={() => handleGetCoaching(s.id)}
          >
            <Text style={[styles.sessionButtonText, selectedSessionId === s.id && styles.selectedSessionText]}>
              Session {s.id} - {new Date(s.created_at).toLocaleDateString()}
            </Text>
            <Text style={styles.scoreText}>Score: {s.overall_score}</Text>
          </TouchableOpacity>
        ))}
        {sessions.length === 0 && <Text style={styles.emptyText}>No sessions available for coaching.</Text>}
      </View>

      {/* Feedback Display */}
      {loading && (
        <View style={styles.loadingBox}>
          <ActivityIndicator size="large" color="#4F46E5" />
          <Text style={styles.loadingText}>The AI Coach is analyzing your speech...</Text>
        </View>
      )}

      {feedback && (
        <View style={styles.feedbackCard}>
          <Text style={styles.feedbackTitle}>Coach's Assessment</Text>
          <Text style={styles.feedbackText}>{feedback}</Text>
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F3F4F6' },
  content: { padding: 16, paddingBottom: 40 },
  header: { flexDirection: 'row', alignItems: 'center', marginBottom: 8 },
  headerTitle: { fontSize: 28, fontWeight: 'bold', color: '#111827', marginLeft: 12 },
  subtitle: { fontSize: 14, color: '#6B7280', marginBottom: 24 },
  sessionList: { marginBottom: 24 },
  sessionButton: {
    flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center',
    backgroundColor: '#fff', padding: 16, borderRadius: 12, marginBottom: 8,
    borderWidth: 1, borderColor: '#E5E7EB',
  },
  selectedSession: { borderColor: '#4F46E5', backgroundColor: '#EEF2FF' },
  sessionButtonText: { fontSize: 16, color: '#374151', fontWeight: '500' },
  selectedSessionText: { color: '#4F46E5', fontWeight: 'bold' },
  scoreText: { fontSize: 14, color: '#6B7280' },
  emptyText: { color: '#6B7280', fontStyle: 'italic', textAlign: 'center' },
  loadingBox: { alignItems: 'center', marginTop: 32 },
  loadingText: { marginTop: 12, color: '#4F46E5', fontWeight: '500' },
  feedbackCard: {
    backgroundColor: '#fff', borderRadius: 16, padding: 20,
    shadowColor: '#000', shadowOffset: { width: 0, height: 4 }, shadowOpacity: 0.1, shadowRadius: 8, elevation: 4,
  },
  feedbackTitle: { fontSize: 20, fontWeight: 'bold', color: '#111827', marginBottom: 12 },
  feedbackText: { fontSize: 15, color: '#374151', lineHeight: 24 },
});
