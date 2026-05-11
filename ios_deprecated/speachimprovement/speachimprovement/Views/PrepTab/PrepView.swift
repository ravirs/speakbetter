import SwiftUI

/// Tab 6: Speech Prep — Outline builder, practice timer, word count.
struct PrepView: View {
    var body: some View {
        NavigationStack {
            TabView {
                OutlineBuilderView()
                    .tabItem { Label("Outline", systemImage: "doc.text") }
                
                PracticeTimerView()
                    .tabItem { Label("Timer", systemImage: "timer.circle") }
                
                WordCountView()
                    .tabItem { Label("Word Count", systemImage: "textformat.123") }
            }
            .navigationTitle("Speech Prep")
        }
    }
}

// MARK: - Outline Builder

struct OutlineBuilderView: View {
    @State private var title = ""
    @State private var opening = ""
    @State private var point1 = ""
    @State private var point2 = ""
    @State private var point3 = ""
    @State private var conclusion = ""
    @State private var cta = ""
    @State private var savedOutlines: [SpeechOutline] = []
    @State private var isSaving = false
    @State private var showSuccess = false
    
    var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                Text("Speech Outline Builder")
                    .font(.title2.bold())
                
                // Form
                VStack(spacing: 12) {
                    outlineField("Speech Title", text: $title, icon: "textformat")
                    outlineField("Opening Hook", text: $opening, icon: "sparkles", multiline: true)
                    outlineField("Point 1", text: $point1, icon: "1.circle", multiline: true)
                    outlineField("Point 2", text: $point2, icon: "2.circle", multiline: true)
                    outlineField("Point 3", text: $point3, icon: "3.circle", multiline: true)
                    outlineField("Conclusion", text: $conclusion, icon: "checkmark.circle", multiline: true)
                    outlineField("Call to Action", text: $cta, icon: "megaphone", multiline: true)
                }
                
                Button {
                    saveOutline()
                } label: {
                    Label("Save Outline", systemImage: "square.and.arrow.down")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.borderedProminent)
                .tint(.indigo)
                .disabled(title.trimmingCharacters(in: .whitespaces).isEmpty || isSaving)
                
                if showSuccess {
                    Label("Outline saved!", systemImage: "checkmark.circle.fill")
                        .foregroundColor(.green)
                        .transition(.scale.combined(with: .opacity))
                }
                
                // Saved outlines
                if !savedOutlines.isEmpty {
                    Divider()
                    
                    Text("Saved Outlines")
                        .font(.headline)
                        .frame(maxWidth: .infinity, alignment: .leading)
                    
                    ForEach(savedOutlines) { outline in
                        outlineCard(outline)
                    }
                }
            }
            .padding()
            .animation(.spring, value: showSuccess)
        }
        .task { await loadOutlines() }
    }
    
    private func outlineField(_ label: String, text: Binding<String>, icon: String, multiline: Bool = false) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Label(label, systemImage: icon)
                .font(.caption.bold())
                .foregroundColor(.secondary)
            
            if multiline {
                TextEditor(text: text)
                    .frame(height: 60)
                    .overlay(
                        RoundedRectangle(cornerRadius: 8)
                            .stroke(.tertiary, lineWidth: 1)
                    )
            } else {
                TextField(label, text: text)
                    .textFieldStyle(.roundedBorder)
            }
        }
    }
    
    private func outlineCard(_ outline: SpeechOutline) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text(outline.title)
                    .font(.headline)
                Spacer()
                if let wc = outline.wordCount, let time = outline.estimatedTime {
                    Text("\(wc) words • \(time)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
            
            if let opening = outline.opening, !opening.isEmpty {
                Text("Opening: \(opening)")
                    .font(.caption)
                    .lineLimit(2)
            }
            
            HStack {
                Spacer()
                Button("Delete", role: .destructive) {
                    deleteOutline(outline.id)
                }
                .font(.caption)
            }
        }
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
    }
    
    private func saveOutline() {
        isSaving = true
        Task {
            do {
                try await APIService.shared.createOutline(
                    title: title, opening: opening,
                    point1: point1, point2: point2, point3: point3,
                    conclusion: conclusion, cta: cta
                )
                await MainActor.run {
                    showSuccess = true
                    clearForm()
                    isSaving = false
                }
                await loadOutlines()
                try? await Task.sleep(for: .seconds(2))
                await MainActor.run { showSuccess = false }
            } catch {
                await MainActor.run { isSaving = false }
            }
        }
    }
    
    private func deleteOutline(_ id: Int) {
        Task {
            try? await APIService.shared.deleteOutline(id: id)
            await loadOutlines()
        }
    }
    
    private func loadOutlines() async {
        do {
            let result = try await APIService.shared.fetchOutlines()
            await MainActor.run { savedOutlines = result.outlines }
        } catch { }
    }
    
    private func clearForm() {
        title = ""; opening = ""; point1 = ""; point2 = ""
        point3 = ""; conclusion = ""; cta = ""
    }
}

// MARK: - Practice Timer

struct PracticeTimerView: View {
    @State private var totalMinutes: Double = 7
    @State private var remaining: TimeInterval = 420
    @State private var isRunning = false
    @State private var timer: Timer?
    @State private var totalSeconds: TimeInterval = 420
    
    var progress: Double {
        totalSeconds > 0 ? remaining / totalSeconds : 0
    }
    
    var timerColor: Color {
        if progress > 0.3 { return .green }
        else if progress > 0.1 { return .orange }
        else { return .red }
    }
    
    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                Text("Practice Timer")
                    .font(.title2.bold())
                
                Stepper("Duration: \(Int(totalMinutes)) minutes", value: $totalMinutes, in: 1...60)
                    .onChange(of: totalMinutes) { _, newValue in
                        if !isRunning {
                            totalSeconds = newValue * 60
                            remaining = totalSeconds
                        }
                    }
                
                // Timer display
                ZStack {
                    Circle()
                        .stroke(timerColor.opacity(0.15), lineWidth: 16)
                    
                    Circle()
                        .trim(from: 0, to: progress)
                        .stroke(timerColor.gradient, style: StrokeStyle(lineWidth: 16, lineCap: .round))
                        .rotationEffect(.degrees(-90))
                        .animation(.linear(duration: 1), value: progress)
                    
                    VStack {
                        if remaining <= 0 {
                            Text("TIME'S UP!")
                                .font(.title.bold())
                                .foregroundColor(.red)
                        } else {
                            Text(formatTime(remaining))
                                .font(.system(size: 48, weight: .bold, design: .monospaced))
                        }
                    }
                }
                .frame(width: 250, height: 250)
                
                // Controls
                HStack(spacing: 16) {
                    Button {
                        startCountdown()
                    } label: {
                        Label("Start", systemImage: "play.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.green)
                    .disabled(isRunning)
                    
                    Button {
                        stopCountdown()
                    } label: {
                        Label("Stop", systemImage: "stop.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.red)
                    .disabled(!isRunning)
                }
            }
            .padding()
        }
    }
    
    private func startCountdown() {
        if remaining <= 0 {
            totalSeconds = totalMinutes * 60
            remaining = totalSeconds
        }
        isRunning = true
        timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { _ in
            if remaining > 0 {
                remaining -= 1
            } else {
                stopCountdown()
                UINotificationFeedbackGenerator().notificationOccurred(.warning)
            }
        }
    }
    
    private func stopCountdown() {
        isRunning = false
        timer?.invalidate()
        timer = nil
    }
    
    private func formatTime(_ seconds: TimeInterval) -> String {
        let mins = Int(seconds) / 60
        let secs = Int(seconds) % 60
        return "\(mins):\(String(format: "%02d", secs))"
    }
}

// MARK: - Word Count

struct WordCountView: View {
    @State private var text = ""
    @State private var wpmEstimate: Double = 140
    
    var wordCount: Int { text.split(separator: " ").count }
    var charCount: Int { text.count }
    var sentenceCount: Int { text.split(omittingEmptySubsequences: true, whereSeparator: { ".!?".contains($0) }).count }
    var estimatedTime: String {
        guard wordCount > 0 else { return "0:00" }
        let totalSec = Double(wordCount) / wpmEstimate * 60
        let mins = Int(totalSec) / 60
        let secs = Int(totalSec) % 60
        return "\(mins):\(String(format: "%02d", secs))"
    }
    var avgWordsPerSentence: Double {
        sentenceCount > 0 ? Double(wordCount) / Double(sentenceCount) : 0
    }
    
    var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                Text("Word Count & Time Estimator")
                    .font(.title2.bold())
                
                TextEditor(text: $text)
                    .frame(height: 200)
                    .overlay(
                        RoundedRectangle(cornerRadius: 8)
                            .stroke(.tertiary, lineWidth: 1)
                    )
                    .overlay(alignment: .topLeading) {
                        if text.isEmpty {
                            Text("Paste or type your speech here...")
                                .foregroundColor(.secondary.opacity(0.5))
                                .padding(8)
                                .allowsHitTesting(false)
                        }
                    }
                
                HStack {
                    Text("Pace: \(Int(wpmEstimate)) WPM")
                    Slider(value: $wpmEstimate, in: 100...200, step: 5)
                }
                
                if wordCount > 0 {
                    LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 12) {
                        countCard("Words", value: "\(wordCount)", icon: "textformat.abc")
                        countCard("Characters", value: "\(charCount)", icon: "character")
                        countCard("Sentences", value: "\(sentenceCount)", icon: "text.justify.left")
                        countCard("Est. Time", value: estimatedTime, icon: "clock")
                    }
                    
                    // Sentence length feedback
                    HStack {
                        Image(systemName: sentenceFeedbackIcon)
                            .foregroundColor(sentenceFeedbackColor)
                        Text(sentenceFeedback)
                            .font(.subheadline)
                    }
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(sentenceFeedbackColor.opacity(0.1), in: RoundedRectangle(cornerRadius: 12))
                }
            }
            .padding()
        }
    }
    
    private func countCard(_ title: String, value: String, icon: String) -> some View {
        VStack(spacing: 6) {
            Image(systemName: icon)
                .foregroundColor(.indigo)
            Text(value)
                .font(.title2.bold())
            Text(title)
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
    }
    
    private var sentenceFeedback: String {
        if avgWordsPerSentence > 25 {
            return "Sentences are quite long. Consider breaking them up."
        } else if avgWordsPerSentence < 10 {
            return "Sentences are short. Consider varying length."
        } else {
            return "Good sentence length for spoken delivery."
        }
    }
    
    private var sentenceFeedbackIcon: String {
        if avgWordsPerSentence > 25 { return "exclamationmark.triangle" }
        else if avgWordsPerSentence < 10 { return "info.circle" }
        else { return "checkmark.circle.fill" }
    }
    
    private var sentenceFeedbackColor: Color {
        if avgWordsPerSentence > 25 { return .orange }
        else if avgWordsPerSentence < 10 { return .blue }
        else { return .green }
    }
}

#Preview {
    PrepView()
}
