import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator } from 'react-native';
import { APIService } from '../services/api';
import { Users, Shuffle } from 'lucide-react-native';

export default function MeetingScreen() {
  const [topic, setTopic] = useState<string | null>(null);
  const [roles, setRoles] = useState<any[]>([]);
  const [loadingTopic, setLoadingTopic] = useState(false);

  useEffect(() => {
    APIService.fetchMeetingRoles().then(setRoles).catch(console.error);
    handleGenerateTopic();
  }, []);

  const handleGenerateTopic = async () => {
    setLoadingTopic(true);
    try {
      const newTopic = await APIService.fetchRandomTopic();
      setTopic(newTopic);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingTopic(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.header}>
        <Users color="#4F46E5" size={32} />
        <Text style={styles.headerTitle}>Meeting Companion</Text>
      </View>

      {/* Table Topics Generator */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Table Topics Generator</Text>
        <Text style={styles.cardDesc}>Practice impromptu speaking with random prompts.</Text>
        
        <View style={styles.topicBox}>
          {loadingTopic ? (
            <ActivityIndicator color="#4F46E5" />
          ) : (
            <Text style={styles.topicText}>{topic || "Click generate to get a topic"}</Text>
          )}
        </View>

        <TouchableOpacity style={styles.primaryButton} onPress={handleGenerateTopic} disabled={loadingTopic}>
          <Shuffle color="#fff" size={20} />
          <Text style={styles.primaryButtonText}>Generate New Topic</Text>
        </TouchableOpacity>
      </View>

      {/* Meeting Roles */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Meeting Roles Guide</Text>
        
        {roles.map((role, i) => (
          <View key={i} style={styles.roleItem}>
            <Text style={styles.roleName}>{role.name}</Text>
            <Text style={styles.roleDesc}>{role.description}</Text>
            <Text style={styles.roleResponsibility}>Key Responsibility: {role.responsibilities[0]}</Text>
          </View>
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F3F4F6' },
  content: { padding: 16, paddingBottom: 40 },
  header: { flexDirection: 'row', alignItems: 'center', marginBottom: 24 },
  headerTitle: { fontSize: 28, fontWeight: 'bold', color: '#111827', marginLeft: 12 },
  card: { backgroundColor: '#fff', borderRadius: 16, padding: 20, marginBottom: 16, shadowColor: '#000', shadowOpacity: 0.05, shadowRadius: 8, elevation: 2 },
  cardTitle: { fontSize: 20, fontWeight: 'bold', color: '#111827', marginBottom: 8 },
  cardDesc: { fontSize: 14, color: '#6B7280', marginBottom: 16 },
  topicBox: { backgroundColor: '#EEF2FF', padding: 24, borderRadius: 12, alignItems: 'center', minHeight: 100, justifyContent: 'center', marginBottom: 16 },
  topicText: { fontSize: 18, color: '#374151', textAlign: 'center', fontWeight: '500', lineHeight: 26 },
  primaryButton: { backgroundColor: '#4F46E5', flexDirection: 'row', paddingVertical: 12, borderRadius: 8, alignItems: 'center', justifyContent: 'center' },
  primaryButtonText: { color: '#fff', fontWeight: 'bold', fontSize: 16, marginLeft: 8 },
  roleItem: { borderBottomWidth: 1, borderColor: '#E5E7EB', paddingVertical: 12 },
  roleName: { fontSize: 16, fontWeight: 'bold', color: '#111827' },
  roleDesc: { fontSize: 14, color: '#4B5563', marginTop: 4 },
  roleResponsibility: { fontSize: 12, color: '#10B981', marginTop: 4, fontStyle: 'italic' }
});
