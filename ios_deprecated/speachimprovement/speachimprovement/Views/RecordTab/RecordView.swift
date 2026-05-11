import SwiftUI
import AVFoundation

/// Tab 1: Record & Analyze — microphone recording + text analysis.
struct RecordView: View {
    @State private var recorder = AudioRecorder()
    @State private var analysisResult: AnalysisResult?
    @State private var isAnalyzing = false
    @State private var errorMessage: String?
    @State private var showTextAnalysis = false
    
    // Text analysis fields
    @State private var textInput = ""
    @State private var textDuration: Double = 300
    
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 24) {
                    // --- Recording Section ---
                    recordingSection
                    
                    Divider()
                    
                    // --- Text Analysis Section ---
                    textAnalysisSection
                    
                    // --- Results ---
                    if let result = analysisResult {
                        Divider()
                        analysisResultView(result)
                    }
                }
                .padding()
            }
            .navigationTitle("Record & Analyze")
        }
        .alert("Error", isPresented: .constant(errorMessage != nil)) {
            Button("OK") { errorMessage = nil }
        } message: {
            Text(errorMessage ?? "")
        }
    }
    
    // MARK: - Recording Section
    
    private var recordingSection: some View {
        VStack(spacing: 16) {
            Text("Speech Recording")
                .font(.headline)
            
            Text("Record your speech, then upload for AI analysis.")
                .font(.subheadline)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
            
            // Recording button
            Button {
                if recorder.isRecording {
                    stopAndAnalyze()
                } else {
                    startRecording()
                }
            } label: {
                VStack(spacing: 12) {
                    Image(systemName: recorder.isRecording ? "stop.circle.fill" : "mic.circle.fill")
                        .font(.system(size: 72))
                        .foregroundStyle(recorder.isRecording ? .red : .indigo)
                        .symbolEffect(.pulse, isActive: recorder.isRecording)
                    
                    Text(recorder.isRecording ? "Stop Recording" : "Start Recording")
                        .font(.headline)
                    
                    if recorder.isRecording {
                        Text(AudioRecorder.formatDuration(recorder.recordingDuration))
                            .font(.title2.monospacedDigit())
                            .foregroundColor(.red)
                    }
                }
            }
            .buttonStyle(.plain)
            
            if isAnalyzing {
                ProgressView("Analyzing your speech...")
                    .padding()
            }
        }
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
    }
    
    // MARK: - Text Analysis Section
    
    private var textAnalysisSection: some View {
        VStack(spacing: 12) {
            DisclosureGroup("Quick Analyze from Text", isExpanded: $showTextAnalysis) {
                VStack(spacing: 12) {
                    TextEditor(text: $textInput)
                        .frame(height: 150)
                        .overlay(
                            RoundedRectangle(cornerRadius: 8)
                                .stroke(.tertiary, lineWidth: 1)
                        )
                        .overlay(alignment: .topLeading) {
                            if textInput.isEmpty {
                                Text("Paste your speech text here...")
                                    .foregroundColor(.secondary.opacity(0.5))
                                    .padding(8)
                                    .allowsHitTesting(false)
                            }
                        }
                    
                    HStack {
                        Text("Duration (seconds):")
                        Slider(value: $textDuration, in: 30...3600, step: 30)
                        Text("\(Int(textDuration))s")
                            .monospacedDigit()
                            .frame(width: 50)
                    }
                    
                    Button("Analyze Text") {
                        analyzeText()
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.indigo)
                    .disabled(textInput.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || isAnalyzing)
                }
                .padding(.top, 8)
            }
            .font(.headline)
        }
    }
    
    // MARK: - Results View
    
    private func analysisResultView(_ result: AnalysisResult) -> some View {
        VStack(spacing: 20) {
            Text("Analysis Report")
                .font(.title2.bold())
            
            // Score gauges
            HStack(spacing: 20) {
                ScoreGauge(value: result.overallScore, label: "Overall", color: .indigo)
                ScoreGauge(value: result.wpm, maxValue: 220, label: "WPM", color: .blue)
                ScoreGauge(value: result.vocabularyScore * 100, label: "Vocab", color: .green)
            }
            
            // Metrics
            HStack {
                metricCard(title: "Fillers", value: "\(result.totalFillers)", subtitle: "\(result.fillerRate)/min")
                metricCard(title: "Words", value: "\(result.totalWords)", subtitle: result.wpmAssessment)
            }
            
            // Filler breakdown
            if !result.fillerCounts.isEmpty {
                VStack(alignment: .leading) {
                    Text("Filler Breakdown")
                        .font(.headline)
                    FillerChartView(fillerCounts: result.fillerCounts)
                }
            }
            
            // Highlighted transcription
            VStack(alignment: .leading, spacing: 8) {
                Text("Transcription")
                    .font(.headline)
                
                highlightedText(result.highlightedSegments)
                    .padding()
                    .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
            }
        }
    }
    
    private func metricCard(title: String, value: String, subtitle: String) -> some View {
        VStack(spacing: 4) {
            Text(title)
                .font(.caption)
                .foregroundColor(.secondary)
            Text(value)
                .font(.title2.bold())
            Text(subtitle)
                .font(.caption2)
                .foregroundColor(.secondary)
                .lineLimit(2)
                .multilineTextAlignment(.center)
        }
        .frame(maxWidth: .infinity)
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
    }
    
    private func highlightedText(_ segments: [HighlightedSegment]) -> some View {
        segments.reduce(Text("")) { result, segment in
            if segment.isFiller {
                return result + Text(segment.text)
                    .foregroundColor(.white)
                    .bold()
                    .backgroundColor(.red)
            } else {
                return result + Text(segment.text)
            }
        }
    }
    
    // MARK: - Actions
    
    private func startRecording() {
        do {
            try recorder.startRecording()
        } catch {
            errorMessage = "Failed to start recording: \(error.localizedDescription)"
        }
    }
    
    private func stopAndAnalyze() {
        guard let result = recorder.stopRecording() else {
            errorMessage = "Failed to save recording"
            return
        }
        
        isAnalyzing = true
        Task {
            do {
                let analysis = try await APIService.shared.analyzeAudio(
                    audioData: result.data,
                    filename: result.filename
                )
                await MainActor.run {
                    self.analysisResult = analysis
                    self.isAnalyzing = false
                }
            } catch {
                await MainActor.run {
                    self.errorMessage = error.localizedDescription
                    self.isAnalyzing = false
                }
            }
        }
    }
    
    private func analyzeText() {
        isAnalyzing = true
        Task {
            do {
                let analysis = try await APIService.shared.analyzeText(
                    text: textInput,
                    durationSeconds: textDuration
                )
                await MainActor.run {
                    self.analysisResult = analysis
                    self.isAnalyzing = false
                }
            } catch {
                await MainActor.run {
                    self.errorMessage = error.localizedDescription
                    self.isAnalyzing = false
                }
            }
        }
    }
}

// Helper for Text background highlighting
extension Text {
    func backgroundColor(_ color: Color) -> Text {
        // Note: Text doesn't support background directly in concatenated Text
        // This is a styling hint; actual implementation uses foregroundColor
        self
    }
}

#Preview {
    RecordView()
}
