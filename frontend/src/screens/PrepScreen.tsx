import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TextInput, TouchableOpacity, Alert } from 'react-native';
import { APIService } from '../services/api';
import { GraduationCap, Plus, Trash2 } from 'lucide-react-native';

export default function PrepScreen() {
  const [outlines, setOutlines] = useState<any[]>([]);
  
  // New Outline Form State
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ title: '', opening: '', point1: '', point2: '', point3: '', conclusion: '', cta: '' });

  useEffect(() => {
    loadOutlines();
  }, []);

  const loadOutlines = async () => {
    try {
      const data = await APIService.fetchOutlines();
      setOutlines(data.outlines || []);
    } catch (err) {
      console.error(err);
    }
  };

  const handleCreate = async () => {
    if (!form.title) return Alert.alert("Error", "Title is required");
    try {
      await APIService.createOutline(form);
      setForm({ title: '', opening: '', point1: '', point2: '', point3: '', conclusion: '', cta: '' });
      setShowForm(false);
      loadOutlines();
    } catch (err) {
      console.error(err);
      Alert.alert("Error", "Could not create outline");
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await APIService.deleteOutline(id);
      loadOutlines();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.header}>
        <GraduationCap color="#4F46E5" size={32} />
        <Text style={styles.headerTitle}>Speech Prep</Text>
      </View>

      {!showForm && (
        <TouchableOpacity style={styles.newButton} onPress={() => setShowForm(true)}>
          <Plus color="#fff" size={20} />
          <Text style={styles.newButtonText}>Create New Outline</Text>
        </TouchableOpacity>
      )}

      {/* Create Form */}
      {showForm && (
        <View style={styles.formCard}>
          <Text style={styles.cardTitle}>New Outline</Text>
          <TextInput style={styles.input} placeholder="Speech Title" value={form.title} onChangeText={(t) => setForm({...form, title: t})} />
          <TextInput style={[styles.input, styles.textArea]} multiline placeholder="Opening (Hook)" value={form.opening} onChangeText={(t) => setForm({...form, opening: t})} />
          <TextInput style={[styles.input, styles.textArea]} multiline placeholder="Point 1" value={form.point1} onChangeText={(t) => setForm({...form, point1: t})} />
          <TextInput style={[styles.input, styles.textArea]} multiline placeholder="Point 2" value={form.point2} onChangeText={(t) => setForm({...form, point2: t})} />
          <TextInput style={[styles.input, styles.textArea]} multiline placeholder="Point 3" value={form.point3} onChangeText={(t) => setForm({...form, point3: t})} />
          <TextInput style={[styles.input, styles.textArea]} multiline placeholder="Conclusion" value={form.conclusion} onChangeText={(t) => setForm({...form, conclusion: t})} />
          <TextInput style={styles.input} placeholder="Call to Action" value={form.cta} onChangeText={(t) => setForm({...form, cta: t})} />
          
          <View style={styles.formActions}>
            <TouchableOpacity style={styles.cancelButton} onPress={() => setShowForm(false)}>
              <Text style={styles.cancelButtonText}>Cancel</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.saveButton} onPress={handleCreate}>
              <Text style={styles.saveButtonText}>Save Outline</Text>
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* Outlines List */}
      <Text style={styles.sectionTitle}>Saved Outlines</Text>
      {outlines.length === 0 ? (
        <Text style={styles.emptyText}>No outlines yet. Create one to organize your next speech.</Text>
      ) : (
        outlines.map((outline) => (
          <View key={outline.id} style={styles.outlineCard}>
            <View style={styles.outlineHeader}>
              <Text style={styles.outlineTitle}>{outline.title}</Text>
              <TouchableOpacity onPress={() => handleDelete(outline.id)}>
                <Trash2 color="#EF4444" size={20} />
              </TouchableOpacity>
            </View>
            <View style={styles.outlineBody}>
              <Text style={styles.outlinePoint}><Text style={styles.bold}>Open:</Text> {outline.opening}</Text>
              <Text style={styles.outlinePoint}><Text style={styles.bold}>1:</Text> {outline.point1}</Text>
              <Text style={styles.outlinePoint}><Text style={styles.bold}>2:</Text> {outline.point2}</Text>
              <Text style={styles.outlinePoint}><Text style={styles.bold}>3:</Text> {outline.point3}</Text>
              <Text style={styles.outlinePoint}><Text style={styles.bold}>Close:</Text> {outline.conclusion}</Text>
              <Text style={styles.outlinePoint}><Text style={styles.bold}>CTA:</Text> {outline.cta}</Text>
            </View>
          </View>
        ))
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F3F4F6' },
  content: { padding: 16, paddingBottom: 40 },
  header: { flexDirection: 'row', alignItems: 'center', marginBottom: 24 },
  headerTitle: { fontSize: 28, fontWeight: 'bold', color: '#111827', marginLeft: 12 },
  newButton: { backgroundColor: '#4F46E5', flexDirection: 'row', padding: 16, borderRadius: 12, alignItems: 'center', justifyContent: 'center', marginBottom: 24 },
  newButtonText: { color: '#fff', fontWeight: 'bold', fontSize: 16, marginLeft: 8 },
  formCard: { backgroundColor: '#fff', borderRadius: 16, padding: 20, marginBottom: 24, shadowColor: '#000', shadowOpacity: 0.05, shadowRadius: 8, elevation: 2 },
  cardTitle: { fontSize: 20, fontWeight: 'bold', color: '#111827', marginBottom: 16 },
  input: { borderWidth: 1, borderColor: '#E5E7EB', borderRadius: 8, padding: 12, marginBottom: 12, backgroundColor: '#F9FAFB' },
  textArea: { height: 80, textAlignVertical: 'top' },
  formActions: { flexDirection: 'row', justifyContent: 'flex-end', marginTop: 12 },
  cancelButton: { padding: 12, marginRight: 8 },
  cancelButtonText: { color: '#6B7280', fontWeight: 'bold' },
  saveButton: { backgroundColor: '#4F46E5', paddingVertical: 12, paddingHorizontal: 20, borderRadius: 8 },
  saveButtonText: { color: '#fff', fontWeight: 'bold' },
  sectionTitle: { fontSize: 20, fontWeight: 'bold', color: '#111827', marginBottom: 12 },
  emptyText: { color: '#6B7280', fontStyle: 'italic', textAlign: 'center', marginTop: 20 },
  outlineCard: { backgroundColor: '#fff', borderRadius: 12, padding: 16, marginBottom: 12, shadowColor: '#000', shadowOpacity: 0.05, shadowRadius: 4, elevation: 2 },
  outlineHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, borderBottomWidth: 1, borderColor: '#F3F4F6', paddingBottom: 8 },
  outlineTitle: { fontSize: 18, fontWeight: 'bold', color: '#111827' },
  outlineBody: { paddingLeft: 4 },
  outlinePoint: { fontSize: 14, color: '#4B5563', marginBottom: 6 },
  bold: { fontWeight: 'bold', color: '#374151' }
});
