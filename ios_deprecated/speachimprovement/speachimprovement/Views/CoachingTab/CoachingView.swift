import SwiftUI

/// Tab 3: AI Coach — personalized coaching feedback.
struct CoachingView: View {
    @State private var sessions: [Session] = []
    @State private var selectedSessionId: Int?
    @State private var feedback: CoachingFeedback?
    @State private var isLoading = false
    @State private var isLoadingSessions = true
    @State private var errorMessage: String?
    
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 24) {
                    if isLoadingSessions {
                        ProgressView("Loading sessions...")
                    } else if sessions.isEmpty {
                        ContentUnavailableView(
                            "No Sessions",
                            systemImage: "brain.head.profile",
                            description: Text("Record a speech first to receive coaching.")
                        )
                    } else {
                        sessionPicker
                        
                        if isLoading {
                            ProgressView("Generating coaching feedback...")
                                .padding()
                        }
                        
                        if let feedback = feedback {
                            feedbackView(feedback)
                        }
                        
                        Divider()
                        quickInsights
                    }
                }
                .padding()
            }
            .navigationTitle("AI Coach")
            .task { await loadSessions() }
        }
    }
    
    // MARK: - Session Picker
    
    private var sessionPicker: some View {
        VStack(spacing: 12) {
            Text("Select a Session")
                .font(.headline)
            
            Picker("Session", selection: $selectedSessionId) {
                Text("Choose...").tag(nil as Int?)
                ForEach(sessions) { session in
                    Text("Session #\(session.id) — \(session.formattedDate)")
                        .tag(session.id as Int?)
                }
            }
            .pickerStyle(.menu)
            
            Button {
                getCoaching()
            } label: {
                Label("Get Coaching Feedback", systemImage: "brain.head.profile")
                    .frame(maxWidth: .infinity)
            }
            .buttonStyle(.borderedProminent)
            .tint(.indigo)
            .disabled(selectedSessionId == nil || isLoading)
        }
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
    }
    
    // MARK: - Feedback View
    
    private func feedbackView(_ feedback: CoachingFeedback) -> some View {
        VStack(spacing: 20) {
            // Summary
            VStack(spacing: 8) {
                ScoreGauge(value: feedback.overallScore, label: "Score", color: .indigo)
                Text(feedback.summary)
                    .font(.subheadline)
                    .multilineTextAlignment(.center)
                    .foregroundColor(.secondary)
            }
            .padding()
            .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
            
            // Focus areas
            VStack(alignment: .leading, spacing: 8) {
                Text("Focus Areas")
                    .font(.headline)
                
                FlowLayout(spacing: 8) {
                    ForEach(feedback.focusAreas, id: \.self) { area in
                        Text(area)
                            .font(.caption.bold())
                            .padding(.horizontal, 12)
                            .padding(.vertical, 6)
                            .background(.orange.opacity(0.15), in: Capsule())
                            .foregroundColor(.orange)
                    }
                }
            }
            
            // Tips
            VStack(alignment: .leading, spacing: 12) {
                Text("Coaching Tips")
                    .font(.headline)
                
                ForEach(Array(feedback.tips.enumerated()), id: \.offset) { index, tip in
                    HStack(alignment: .top, spacing: 12) {
                        Text("\(index + 1)")
                            .font(.caption.bold())
                            .frame(width: 24, height: 24)
                            .background(.indigo, in: Circle())
                            .foregroundColor(.white)
                        
                        Text(tip)
                            .font(.subheadline)
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(
                        RoundedRectangle(cornerRadius: 12)
                            .fill(.blue.opacity(0.05))
                            .overlay(
                                RoundedRectangle(cornerRadius: 12)
                                    .stroke(.blue.opacity(0.1), lineWidth: 1)
                            )
                    )
                }
            }
            
            Text("Method: \(feedback.method)")
                .font(.caption)
                .foregroundColor(.secondary.opacity(0.5))
        }
    }
    
    // MARK: - Quick Insights
    
    private var quickInsights: some View {
        Group {
            if let latest = sessions.first {
                VStack(spacing: 12) {
                    Text("Quick Insights (Latest Session)")
                        .font(.headline)
                        .frame(maxWidth: .infinity, alignment: .leading)
                    
                    let durationMin = (latest.durationSeconds ?? 60) / 60.0
                    let fillerRate = durationMin > 0 ? Double(latest.fillerCount) / durationMin : 0
                    
                    HStack(spacing: 12) {
                        insightCard("Filler Rate", value: String(format: "%.1f/min", fillerRate), color: .red)
                        insightCard("Pace", value: "\(Int(latest.wpm)) WPM", color: .blue)
                        insightCard("Vocabulary", value: String(format: "%.0f%%", latest.vocabularyScore * 100), color: .green)
                    }
                }
            }
        }
    }
    
    private func insightCard(_ title: String, value: String, color: Color) -> some View {
        VStack(spacing: 6) {
            Text(value)
                .font(.headline.bold())
                .foregroundColor(color)
            Text(title)
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
    }
    
    // MARK: - Actions
    
    private func loadSessions() async {
        do {
            let result = try await APIService.shared.fetchSessions()
            await MainActor.run {
                sessions = result.sessions
                isLoadingSessions = false
            }
        } catch {
            await MainActor.run {
                errorMessage = error.localizedDescription
                isLoadingSessions = false
            }
        }
    }
    
    private func getCoaching() {
        guard let id = selectedSessionId else { return }
        isLoading = true
        Task {
            do {
                let result = try await APIService.shared.fetchCoaching(sessionId: id)
                await MainActor.run {
                    feedback = result
                    isLoading = false
                }
            } catch {
                await MainActor.run {
                    errorMessage = error.localizedDescription
                    isLoading = false
                }
            }
        }
    }
}

/// Simple flow layout for tags (focus areas).
struct FlowLayout: Layout {
    var spacing: CGFloat = 8
    
    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let result = computeLayout(proposal: proposal, subviews: subviews)
        return result.size
    }
    
    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let result = computeLayout(proposal: proposal, subviews: subviews)
        for (index, position) in result.positions.enumerated() {
            subviews[index].place(at: CGPoint(x: bounds.minX + position.x, y: bounds.minY + position.y), proposal: .unspecified)
        }
    }
    
    private func computeLayout(proposal: ProposedViewSize, subviews: Subviews) -> (size: CGSize, positions: [CGPoint]) {
        let maxWidth = proposal.width ?? .infinity
        var positions: [CGPoint] = []
        var x: CGFloat = 0
        var y: CGFloat = 0
        var rowHeight: CGFloat = 0
        
        for subview in subviews {
            let size = subview.sizeThatFits(.unspecified)
            if x + size.width > maxWidth && x > 0 {
                x = 0
                y += rowHeight + spacing
                rowHeight = 0
            }
            positions.append(CGPoint(x: x, y: y))
            rowHeight = max(rowHeight, size.height)
            x += size.width + spacing
        }
        
        return (CGSize(width: maxWidth, height: y + rowHeight), positions)
    }
}

#Preview {
    CoachingView()
}
