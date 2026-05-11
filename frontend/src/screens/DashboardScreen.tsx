import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, ActivityIndicator } from 'react-native';
import { APIService } from '../services/api';
import { TrendingUp, Clock, Activity } from 'lucide-react-native';

export default function DashboardScreen() {
  const [stats, setStats] = useState<any>(null);
  const [sessions, setSessions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [statsData, sessionsData] = await Promise.all([
        APIService.fetchDashboardStats(),
        APIService.fetchSessions(10, 0)
      ]);
      setStats(statsData);
      setSessions(sessionsData.sessions || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#4F46E5" />
      </View>
    );
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.headerTitle}>Dashboard</Text>

      {/* Stats Overview */}
      <View style={styles.statsContainer}>
        <View style={styles.statCard}>
          <TrendingUp color="#4F46E5" size={24} />
          <Text style={styles.statValue}>{stats?.average_score?.toFixed(1) || '0.0'}</Text>
          <Text style={styles.statLabel}>Avg Score</Text>
        </View>
        <View style={styles.statCard}>
          <Activity color="#10B981" size={24} />
          <Text style={styles.statValue}>{stats?.total_sessions || 0}</Text>
          <Text style={styles.statLabel}>Sessions</Text>
        </View>
        <View style={styles.statCard}>
          <Clock color="#F59E0B" size={24} />
          <Text style={styles.statValue}>{stats?.total_duration_minutes || 0}m</Text>
          <Text style={styles.statLabel}>Practice Time</Text>
        </View>
      </View>

      {/* Recent Sessions */}
      <Text style={styles.sectionTitle}>Recent Sessions</Text>
      {sessions.length === 0 ? (
        <Text style={styles.emptyText}>No sessions yet. Record a speech to get started!</Text>
      ) : (
        sessions.map((session, i) => (
          <View key={i} style={styles.sessionCard}>
            <View style={styles.sessionHeader}>
              <Text style={styles.sessionDate}>{new Date(session.created_at).toLocaleDateString()}</Text>
              <View style={styles.scoreBadge}>
                <Text style={styles.scoreText}>{session.overall_score}</Text>
              </View>
            </View>
            <Text style={styles.sessionNotes}>{session.notes || 'No notes provided'}</Text>
            <Text style={styles.sessionDuration}>Duration: {session.duration_seconds}s</Text>
          </View>
        ))
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F3F4F6' },
  center: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  content: { padding: 16, paddingBottom: 40 },
  headerTitle: { fontSize: 28, fontWeight: 'bold', color: '#111827', marginBottom: 20 },
  statsContainer: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 24 },
  statCard: {
    flex: 1, backgroundColor: '#fff', borderRadius: 12, padding: 16,
    alignItems: 'center', marginHorizontal: 4,
    shadowColor: '#000', shadowOffset: { width: 0, height: 2 }, shadowOpacity: 0.05, shadowRadius: 4, elevation: 2,
  },
  statValue: { fontSize: 24, fontWeight: 'bold', color: '#111827', marginTop: 8 },
  statLabel: { fontSize: 12, color: '#6B7280', marginTop: 4 },
  sectionTitle: { fontSize: 20, fontWeight: 'bold', color: '#111827', marginBottom: 12 },
  emptyText: { color: '#6B7280', fontStyle: 'italic', textAlign: 'center', marginTop: 20 },
  sessionCard: {
    backgroundColor: '#fff', borderRadius: 12, padding: 16, marginBottom: 12,
    shadowColor: '#000', shadowOffset: { width: 0, height: 2 }, shadowOpacity: 0.05, shadowRadius: 4, elevation: 2,
  },
  sessionHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  sessionDate: { fontSize: 16, fontWeight: '600', color: '#374151' },
  scoreBadge: { backgroundColor: '#EEF2FF', paddingHorizontal: 10, paddingVertical: 4, borderRadius: 12 },
  scoreText: { color: '#4F46E5', fontWeight: 'bold' },
  sessionNotes: { color: '#4B5563', fontSize: 14, marginBottom: 8 },
  sessionDuration: { color: '#9CA3AF', fontSize: 12 },
});
