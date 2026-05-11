import SwiftUI

/// Tab 5: Meeting Companion — Timer, Table Topics, Ah Counter, Roles.
struct MeetingView: View {
    var body: some View {
        NavigationStack {
            TabView {
                SpeechTimerView()
                    .tabItem { Label("Timer", systemImage: "timer") }
                
                TableTopicsView()
                    .tabItem { Label("Topics", systemImage: "questionmark.bubble") }
                
                AhCounterView()
                    .tabItem { Label("Ah Counter", systemImage: "hand.tap") }
                
                RolesView()
                    .tabItem { Label("Roles", systemImage: "person.text.rectangle") }
            }
            .navigationTitle("Meeting Companion")
        }
    }
}

// MARK: - Speech Timer

struct SpeechTimerView: View {
    @State private var greenMinutes: Double = 5
    @State private var yellowMinutes: Double = 6
    @State private var redMinutes: Double = 7
    @State private var elapsed: TimeInterval = 0
    @State private var isRunning = false
    @State private var timer: Timer?
    
    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                Text("Speech Timer")
                    .font(.title2.bold())
                
                // Time config
                HStack(spacing: 16) {
                    timeConfig("Green", value: $greenMinutes, color: .green)
                    timeConfig("Yellow", value: $yellowMinutes, color: .orange)
                    timeConfig("Red", value: $redMinutes, color: .red)
                }
                
                // Timer display
                TimerDisplayView(
                    elapsed: elapsed,
                    greenTime: greenMinutes * 60,
                    yellowTime: yellowMinutes * 60,
                    redTime: redMinutes * 60
                )
                
                // Controls
                HStack(spacing: 16) {
                    Button {
                        startTimer()
                    } label: {
                        Label("Start", systemImage: "play.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.green)
                    .disabled(isRunning)
                    
                    Button {
                        stopTimer()
                    } label: {
                        Label("Stop", systemImage: "stop.fill")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.red)
                    .disabled(!isRunning)
                    
                    Button {
                        resetTimer()
                    } label: {
                        Label("Reset", systemImage: "arrow.counterclockwise")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.bordered)
                }
                
                // Legend
                HStack(spacing: 8) {
                    legendChip("Green: \(Int(greenMinutes))m", color: .green)
                    legendChip("Yellow: \(Int(yellowMinutes))m", color: .orange)
                    legendChip("Red: \(Int(redMinutes))m", color: .red)
                }
            }
            .padding()
        }
    }
    
    private func timeConfig(_ label: String, value: Binding<Double>, color: Color) -> some View {
        VStack {
            Text(label)
                .font(.caption.bold())
                .foregroundColor(color)
            Stepper("\(Int(value.wrappedValue))m", value: value, in: 1...30)
                .labelsHidden()
            Text("\(Int(value.wrappedValue)) min")
                .font(.caption2)
        }
    }
    
    private func legendChip(_ text: String, color: Color) -> some View {
        Text(text)
            .font(.caption.bold())
            .padding(.horizontal, 12)
            .padding(.vertical, 6)
            .background(color, in: Capsule())
            .foregroundColor(.white)
    }
    
    private func startTimer() {
        isRunning = true
        timer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { _ in
            elapsed += 1
        }
    }
    
    private func stopTimer() {
        isRunning = false
        timer?.invalidate()
        timer = nil
    }
    
    private func resetTimer() {
        stopTimer()
        elapsed = 0
    }
}

// MARK: - Table Topics

struct TableTopicsView: View {
    @State private var currentTopic: String?
    @State private var isLoading = false
    
    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                Text("Table Topics")
                    .font(.title2.bold())
                
                Text("Get a random impromptu speaking topic.")
                    .foregroundColor(.secondary)
                
                Button {
                    fetchTopic()
                } label: {
                    Label("Generate Topic", systemImage: "dice.fill")
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 4)
                }
                .buttonStyle(.borderedProminent)
                .tint(.indigo)
                .disabled(isLoading)
                
                if let topic = currentTopic {
                    Text(topic)
                        .font(.title3.bold())
                        .multilineTextAlignment(.center)
                        .padding(30)
                        .frame(maxWidth: .infinity)
                        .background(
                            LinearGradient(
                                colors: [.indigo, .purple],
                                startPoint: .topLeading,
                                endPoint: .bottomTrailing
                            )
                            .clipShape(RoundedRectangle(cornerRadius: 20))
                        )
                        .foregroundColor(.white)
                        .transition(.scale.combined(with: .opacity))
                }
            }
            .padding()
            .animation(.spring, value: currentTopic)
        }
    }
    
    private func fetchTopic() {
        isLoading = true
        Task {
            do {
                let topic = try await APIService.shared.fetchRandomTopic()
                await MainActor.run {
                    currentTopic = topic
                    isLoading = false
                }
            } catch {
                await MainActor.run { isLoading = false }
            }
        }
    }
}

// MARK: - Ah Counter

struct AhCounterView: View {
    @State private var speakers: [String: Int] = [:]
    @State private var newSpeakerName = ""
    
    var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                Text("Ah Counter")
                    .font(.title2.bold())
                
                Text("Tap to count filler words for speakers.")
                    .foregroundColor(.secondary)
                
                // Add speaker
                HStack {
                    TextField("Speaker name", text: $newSpeakerName)
                        .textFieldStyle(.roundedBorder)
                    
                    Button("Add") {
                        if !newSpeakerName.trimmingCharacters(in: .whitespaces).isEmpty {
                            speakers[newSpeakerName] = 0
                            newSpeakerName = ""
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(.indigo)
                }
                
                // Speaker counters
                ForEach(speakers.keys.sorted(), id: \.self) { speaker in
                    HStack {
                        VStack(alignment: .leading) {
                            Text(speaker)
                                .font(.headline)
                            Text("\(speakers[speaker] ?? 0) filler words")
                                .font(.caption)
                                .foregroundColor(.secondary)
                        }
                        
                        Spacer()
                        
                        Button {
                            speakers[speaker, default: 0] += 1
                            // Haptic feedback
                            UIImpactFeedbackGenerator(style: .light).impactOccurred()
                        } label: {
                            Text("+1")
                                .font(.headline.bold())
                                .frame(width: 50, height: 44)
                        }
                        .buttonStyle(.borderedProminent)
                        .tint(.red)
                        
                        Button {
                            speakers[speaker] = 0
                        } label: {
                            Image(systemName: "arrow.counterclockwise")
                        }
                        .buttonStyle(.bordered)
                    }
                    .padding()
                    .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
                }
                
                if !speakers.isEmpty {
                    Button("Clear All", role: .destructive) {
                        speakers = [:]
                    }
                }
            }
            .padding()
        }
    }
}

// MARK: - Meeting Roles

struct RolesView: View {
    @State private var roles: [MeetingRole] = []
    @State private var assignments: [String: String] = [:]
    @State private var isLoading = true
    
    var body: some View {
        ScrollView {
            VStack(spacing: 16) {
                Text("Meeting Roles")
                    .font(.title2.bold())
                
                if isLoading {
                    ProgressView()
                } else {
                    ForEach(roles) { role in
                        HStack(alignment: .top) {
                            VStack(alignment: .leading, spacing: 4) {
                                Text(role.role)
                                    .font(.subheadline.bold())
                                Text(role.description)
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }
                            
                            Spacer()
                            
                            TextField("Assign to...", text: Binding(
                                get: { assignments[role.role] ?? "" },
                                set: { assignments[role.role] = $0 }
                            ))
                            .textFieldStyle(.roundedBorder)
                            .frame(width: 130)
                        }
                        .padding()
                        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
                    }
                }
            }
            .padding()
        }
        .task { await loadRoles() }
    }
    
    private func loadRoles() async {
        do {
            let result = try await APIService.shared.fetchMeetingRoles()
            await MainActor.run {
                roles = result
                isLoading = false
            }
        } catch {
            await MainActor.run { isLoading = false }
        }
    }
}

#Preview {
    MeetingView()
}
