import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator } from 'react-native';
import { APIService } from '../services/api';
import { CheckCircle, Circle, Route } from 'lucide-react-native';

export default function PathwaysScreen() {
  const [pathways, setPathways] = useState<any[]>([]);
  const [selectedPath, setSelectedPath] = useState<any | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPathways();
  }, []);

  const loadPathways = async () => {
    try {
      const data = await APIService.fetchPathways();
      setPathways(data.pathways || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectPath = async (name: string) => {
    setLoading(true);
    try {
      const data = await APIService.fetchPathwayDetail(name);
      setSelectedPath(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const toggleProject = async (projectNumber: number, currentStatus: boolean) => {
    if (!selectedPath) return;
    try {
      // Optimistic update
      setSelectedPath((prev: any) => ({
        ...prev,
        projects: prev.projects.map((p: any) => p.project_number === projectNumber ? { ...p, completed: !currentStatus } : p)
      }));
      await APIService.toggleProject(selectedPath.name, projectNumber, !currentStatus);
    } catch (err) {
      console.error(err);
      // Revert on failure
      handleSelectPath(selectedPath.name);
    }
  };

  if (loading && pathways.length === 0) {
    return <View style={styles.center}><ActivityIndicator size="large" color="#4F46E5" /></View>;
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.header}>
        <Route color="#4F46E5" size={32} />
        <Text style={styles.headerTitle}>Toastmasters Pathways</Text>
      </View>
      <Text style={styles.subtitle}>Track your progress through the educational program.</Text>

      {/* Pathway Selection */}
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.pathwayScroll}>
        {pathways.map((p, i) => (
          <TouchableOpacity 
            key={i} 
            style={[styles.pathChip, selectedPath?.name === p.name && styles.selectedPathChip]}
            onPress={() => handleSelectPath(p.name)}
          >
            <Text style={[styles.pathChipText, selectedPath?.name === p.name && styles.selectedPathChipText]}>{p.name}</Text>
          </TouchableOpacity>
        ))}
      </ScrollView>

      {/* Pathway Details */}
      {selectedPath && (
        <View style={styles.detailCard}>
          <Text style={styles.detailTitle}>{selectedPath.name}</Text>
          <Text style={styles.detailDesc}>{selectedPath.description}</Text>

          <View style={styles.projectsList}>
            {selectedPath.projects?.map((proj: any) => (
              <TouchableOpacity 
                key={proj.project_number} 
                style={styles.projectItem}
                onPress={() => toggleProject(proj.project_number, proj.completed)}
              >
                {proj.completed ? <CheckCircle color="#10B981" size={24} /> : <Circle color="#9CA3AF" size={24} />}
                <View style={styles.projectInfo}>
                  <Text style={[styles.projectTitle, proj.completed && styles.projectTitleCompleted]}>
                    Level {proj.level}: {proj.title}
                  </Text>
                  <Text style={styles.projectDesc}>{proj.description}</Text>
                </View>
              </TouchableOpacity>
            ))}
          </View>
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F3F4F6' },
  center: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  content: { padding: 16, paddingBottom: 40 },
  header: { flexDirection: 'row', alignItems: 'center', marginBottom: 8 },
  headerTitle: { fontSize: 28, fontWeight: 'bold', color: '#111827', marginLeft: 12 },
  subtitle: { fontSize: 14, color: '#6B7280', marginBottom: 24 },
  pathwayScroll: { marginBottom: 20 },
  pathChip: {
    backgroundColor: '#fff', paddingHorizontal: 16, paddingVertical: 10, borderRadius: 20,
    marginRight: 12, borderWidth: 1, borderColor: '#E5E7EB',
  },
  selectedPathChip: { backgroundColor: '#4F46E5', borderColor: '#4F46E5' },
  pathChipText: { color: '#374151', fontWeight: '500' },
  selectedPathChipText: { color: '#fff' },
  detailCard: { backgroundColor: '#fff', borderRadius: 16, padding: 20, shadowColor: '#000', shadowOpacity: 0.05, shadowRadius: 8, elevation: 2 },
  detailTitle: { fontSize: 22, fontWeight: 'bold', color: '#111827', marginBottom: 8 },
  detailDesc: { fontSize: 14, color: '#6B7280', marginBottom: 20 },
  projectsList: { borderTopWidth: 1, borderColor: '#E5E7EB', paddingTop: 16 },
  projectItem: { flexDirection: 'row', alignItems: 'flex-start', marginBottom: 16 },
  projectInfo: { marginLeft: 12, flex: 1 },
  projectTitle: { fontSize: 16, fontWeight: '600', color: '#111827' },
  projectTitleCompleted: { color: '#6B7280', textDecorationLine: 'line-through' },
  projectDesc: { fontSize: 13, color: '#6B7280', marginTop: 4 },
});
