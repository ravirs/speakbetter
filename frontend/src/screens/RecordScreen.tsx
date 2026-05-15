import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, TextInput, ActivityIndicator, Alert, Platform } from 'react-native';
import { Audio } from 'expo-av';
import { Mic, Square } from 'lucide-react-native';
import { APIService, AnalysisResult } from '../services/api';

export default function RecordScreen() {
  const [recording, setRecording] = useState<Audio.Recording | null>(null);
  const [isRecording, setIsRecording] = useState(false);
  const [duration, setDuration] = useState(0);
  const [audioUri, setAudioUri] = useState<string | null>(null);
  
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const [textInput, setTextInput] = useState('');
  const [textDuration, setTextDuration] = useState('300');
  
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (isRecording) {
      interval = setInterval(() => {
        setDuration((prev) => prev + 1);
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [isRecording]);

  const startRecording = async () => {
    try {
      setResult(null);
      setAudioUri(null);
      
      const permission = await Audio.requestPermissionsAsync();
      if (permission.status === 'granted') {
        await Audio.setAudioModeAsync({
          allowsRecordingIOS: true,
          playsInSilentModeIOS: true,
        });

        const customOptions = {
          ...Audio.RecordingOptionsPresets.HIGH_QUALITY,
          ios: {
            ...Audio.RecordingOptionsPresets.HIGH_QUALITY.ios,
            extension: '.m4a',
            outputFormat: Audio.IOSOutputFormat.MPEG4AAC,
          }
        };

        const { recording } = await Audio.Recording.createAsync(customOptions);
        setRecording(recording);
        setIsRecording(true);
        setDuration(0);
      } else {
        Alert.alert('Permission Denied', 'Please grant microphone permissions to record audio.');
      }
    } catch (err) {
      console.error('Failed to start recording', err);
      Alert.alert('Error', 'Failed to start recording.');
    }
  };

  const stopRecording = async () => {
    if (!recording) return;

    try {
      setIsRecording(false);
      await recording.stopAndUnloadAsync();
      await Audio.setAudioModeAsync({ allowsRecordingIOS: false });
      
      const uri = recording.getURI();
      if (uri) setAudioUri(uri);
    } catch (err) {
      console.error(err);
      Alert.alert('Error', 'Failed to stop recording.');
    }
  };

  const submitAudioForAnalysis = async () => {
    if (!audioUri) return;
    try {
      setIsAnalyzing(true);
      const analysis = await APIService.analyzeAudio(audioUri, "");
      setResult(analysis);
    } catch (err: any) {
      console.error(err);
      Alert.alert('Analysis Failed', err.message || 'An error occurred during analysis.');
    } finally {
      setIsAnalyzing(false);
      setRecording(null);
      setAudioUri(null);
    }
  };

  const discardAudio = () => {
    setAudioUri(null);
    setResult(null);
    setDuration(0);
  };

  const analyzeText = async () => {
    if (!textInput.trim()) return;
    try {
      setIsAnalyzing(true);
      const analysis = await APIService.analyzeText(textInput, parseInt(textDuration) || 300, "");
      setResult(analysis);
    } catch (err: any) {
      console.error(err);
      Alert.alert('Analysis Failed', err.message || 'An error occurred during analysis.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const formatDuration = (secs: number) => {
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return `${m}:${s < 10 ? '0' : ''}${s}`;
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.card}>
        <Text style={styles.cardTitle}>Speech Recording</Text>
        <Text style={styles.cardSubtitle}>Record your speech, then upload for AI analysis.</Text>
        
        <View style={styles.recordContainer}>
          {!audioUri ? (
            <TouchableOpacity 
              style={[styles.recordButton, isRecording ? styles.recordingActive : null]} 
              onPress={isRecording ? stopRecording : startRecording}
              disabled={isAnalyzing}
            >
              {isRecording ? <Square color="#fff" size={32} /> : <Mic color="#fff" size={32} />}
            </TouchableOpacity>
          ) : (
            <View style={styles.actionButtonsRow}>
              <TouchableOpacity style={styles.secondaryButton} onPress={discardAudio} disabled={isAnalyzing}>
                <Text style={styles.secondaryButtonText}>Discard</Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.primaryButtonAction} onPress={submitAudioForAnalysis} disabled={isAnalyzing}>
                <Text style={styles.primaryButtonText}>Get AI Analysis</Text>
              </TouchableOpacity>
            </View>
          )}
          <Text style={styles.durationText}>
            {!audioUri 
              ? (isRecording ? formatDuration(duration) : "Tap to Start") 
              : `Recorded: ${formatDuration(duration)}`}
          </Text>
        </View>

        {isAnalyzing && (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#4F46E5" />
            <Text style={styles.loadingText}>Analyzing your speech...</Text>
          </View>
        )}
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Quick Analyze from Text</Text>
        <TextInput
          style={styles.textInput}
          multiline
          placeholder="Paste your speech text here..."
          value={textInput}
          onChangeText={setTextInput}
        />
        <View style={styles.row}>
          <Text style={styles.label}>Duration (sec):</Text>
          <TextInput
            style={styles.durationInput}
            keyboardType="numeric"
            value={textDuration}
            onChangeText={setTextDuration}
          />
        </View>
        <TouchableOpacity style={styles.primaryButton} onPress={analyzeText} disabled={isAnalyzing || !textInput.trim()}>
          <Text style={styles.primaryButtonText}>Analyze Text</Text>
        </TouchableOpacity>
      </View>

      {result && (
        <View style={styles.resultCard}>
          <Text style={styles.cardTitle}>Analysis Report</Text>
          
          <View style={styles.scoreRow}>
            <View style={styles.scoreBox}>
              <Text style={styles.scoreValue}>{result.overall_score}</Text>
              <Text style={styles.scoreLabel}>Overall</Text>
            </View>
            <View style={styles.scoreBox}>
              <Text style={styles.scoreValue}>{result.wpm}</Text>
              <Text style={styles.scoreLabel}>WPM</Text>
            </View>
            <View style={styles.scoreBox}>
              <Text style={styles.scoreValue}>{Math.round(result.vocabulary_score * 100)}</Text>
              <Text style={styles.scoreLabel}>Vocab</Text>
            </View>
          </View>

          <View style={styles.metricsRow}>
            <View style={styles.metricBox}>
              <Text style={styles.metricLabel}>Fillers</Text>
              <Text style={styles.metricValue}>{result.total_fillers}</Text>
              <Text style={styles.metricSubtitle}>{result.filler_rate}/min</Text>
            </View>
            <View style={styles.metricBox}>
              <Text style={styles.metricLabel}>Words</Text>
              <Text style={styles.metricValue}>{result.total_words}</Text>
              <Text style={styles.metricSubtitle}>{result.wpm_assessment}</Text>
            </View>
          </View>

          <Text style={styles.sectionTitle}>Transcription</Text>
          <View style={styles.transcriptBox}>
            <Text style={styles.transcriptText}>
              {result.highlighted_segments?.map((seg, i) => (
                <Text key={i} style={[seg.isFiller ? styles.fillerText : null]} >
                  {seg.text}
                </Text>
              ))}
            </Text>
          </View>
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F3F4F6',
  },
  content: {
    padding: 16,
    paddingBottom: 40,
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  cardTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#111827',
    marginBottom: 8,
  },
  cardSubtitle: {
    fontSize: 14,
    color: '#6B7280',
    marginBottom: 20,
    textAlign: 'center',
  },
  recordContainer: {
    alignItems: 'center',
    marginBottom: 10,
  },
  recordButton: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: '#4F46E5',
    justifyContent: 'center',
    alignItems: 'center',
    shadowColor: '#4F46E5',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
    marginBottom: 12,
  },
  recordingActive: {
    backgroundColor: '#EF4444',
    shadowColor: '#EF4444',
  },
  durationText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#374151',
  },
  loadingContainer: {
    marginTop: 20,
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 10,
    color: '#4F46E5',
    fontWeight: '500',
  },
  textInput: {
    borderWidth: 1,
    borderColor: '#E5E7EB',
    borderRadius: 8,
    padding: 12,
    height: 120,
    textAlignVertical: 'top',
    marginBottom: 12,
    backgroundColor: '#F9FAFB',
  },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  label: {
    fontSize: 14,
    color: '#374151',
    marginRight: 8,
  },
  durationInput: {
    borderWidth: 1,
    borderColor: '#E5E7EB',
    borderRadius: 8,
    padding: 8,
    width: 80,
    textAlign: 'center',
    backgroundColor: '#F9FAFB',
  },
  primaryButton: {
    backgroundColor: '#4F46E5',
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  primaryButtonText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 16,
  },
  actionButtonsRow: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 12,
    gap: 12,
  },
  secondaryButton: {
    backgroundColor: '#F3F4F6',
    paddingVertical: 12,
    paddingHorizontal: 20,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  secondaryButtonText: {
    color: '#4B5563',
    fontWeight: 'bold',
  },
  primaryButtonAction: {
    backgroundColor: '#10B981',
    paddingVertical: 12,
    paddingHorizontal: 20,
    borderRadius: 8,
  },
  resultCard: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  scoreRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  scoreBox: {
    alignItems: 'center',
  },
  scoreValue: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#4F46E5',
  },
  scoreLabel: {
    fontSize: 12,
    color: '#6B7280',
    marginTop: 4,
  },
  metricsRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  metricBox: {
    flex: 1,
    backgroundColor: '#F3F4F6',
    borderRadius: 8,
    padding: 12,
    alignItems: 'center',
    marginHorizontal: 4,
  },
  metricLabel: {
    fontSize: 12,
    color: '#6B7280',
    marginBottom: 4,
  },
  metricValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#111827',
  },
  metricSubtitle: {
    fontSize: 10,
    color: '#6B7280',
    marginTop: 2,
    textAlign: 'center',
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#111827',
    marginBottom: 8,
    marginTop: 12,
  },
  transcriptBox: {
    backgroundColor: '#F9FAFB',
    padding: 16,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#E5E7EB',
  },
  transcriptText: {
    fontSize: 15,
    lineHeight: 24,
    color: '#374151',
  },
  fillerText: {
    color: '#EF4444',
    fontWeight: 'bold',
    backgroundColor: '#FEE2E2',
  },
});
