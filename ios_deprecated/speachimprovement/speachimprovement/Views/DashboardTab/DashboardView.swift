import SwiftUI
import Charts

/// Tab 2: Dashboard — stats, trends, and session history.
struct DashboardView: View {
    @State private var stats: DashboardStats?
    @State private var isLoading = true
    @State private var errorMessage: String?
    
    var body: some View {
        NavigationStack {
            Group {
                if isLoading {
                    ProgressView("Loading dashboard...")
                } else if let error = errorMessage {
                    ContentUnavailableView(
                        "Error Loading Data",
                        systemImage: "exclamationmark.triangle",
                        description: Text(error)
                    )
                } else if let stats = stats {
                    dashboardContent(stats)
                } else {
                    ContentUnavailableView(
                        "No Sessions Yet",
                        systemImage: "chart.line.uptrend.xyaxis",
                        description: Text("Record a speech to see your stats here.")
                    )
                }
            }
            .navigationTitle("Dashboard")
            .task { await loadStats() }
            .refreshable { await loadStats() }
        }
    }
    
    private func dashboardContent(_ stats: DashboardStats) -> some View {
        ScrollView {
            VStack(spacing: 24) {
                // Summary metrics
                summarySection(stats)
                
                // Personal bests
                if let bests = stats.personalBests {
                    personalBestsSection(bests)
                }
                
                // Trend charts
                if stats.sessions.count > 1 {
                    trendsSection(stats.sessions)
                }
                
                // Filler breakdown
                if !stats.aggregateFillers.isEmpty {
                    fillerBreakdownSection(stats.aggregateFillers)
                }
                
                // Session history
                sessionHistorySection(stats.sessions)
            }
            .padding()
        }
    }
    
    // MARK: - Sections
    
    private func summarySection(_ stats: DashboardStats) -> some View {
        VStack(spacing: 12) {
            Text("Overview")
                .font(.headline)
                .frame(maxWidth: .infinity, alignment: .leading)
            
            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 12) {
                statCard("Total Sessions", value: "\(stats.totalSessions)", icon: "number.circle")
                
                if let latest = stats.latestSession {
                    statCard("Latest WPM", value: "\(Int(latest.wpm))", icon: "speedometer")
                    statCard("Latest Fillers", value: "\(latest.fillerCount)", icon: "exclamationmark.bubble")
                    statCard("Latest Vocab", value: String(format: "%.0f%%", latest.vocabularyScore * 100), icon: "textformat.abc")
                }
            }
            
            if let improvement = stats.fillerImprovementPct {
                HStack {
                    Image(systemName: improvement < 0 ? "arrow.down.circle.fill" : "arrow.up.circle.fill")
                        .foregroundColor(improvement < 0 ? .green : .red)
                    Text("Filler \(improvement < 0 ? "improved" : "increased") by \(abs(Int(improvement)))% since first session")
                        .font(.subheadline)
                }
                .padding()
                .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
            }
        }
    }
    
    private func personalBestsSection(_ bests: PersonalBests) -> some View {
        VStack(spacing: 12) {
            Text("Personal Bests")
                .font(.headline)
                .frame(maxWidth: .infinity, alignment: .leading)
            
            HStack(spacing: 12) {
                if let wpm = bests.bestWpm {
                    bestCard("Best WPM", value: "\(Int(wpm))", icon: "trophy.fill", color: .blue)
                }
                if let fillers = bests.fewestFillers {
                    bestCard("Fewest Fillers", value: "\(fillers)", icon: "star.fill", color: .orange)
                }
                if let vocab = bests.bestVocab {
                    bestCard("Best Vocab", value: String(format: "%.0f%%", vocab * 100), icon: "medal.fill", color: .green)
                }
            }
        }
    }
    
    private func trendsSection(_ sessions: [Session]) -> some View {
        VStack(spacing: 16) {
            Text("Trends")
                .font(.headline)
                .frame(maxWidth: .infinity, alignment: .leading)
            
            VStack(alignment: .leading, spacing: 4) {
                Text("Filler Rate")
                    .font(.subheadline.bold())
                    .foregroundColor(.red)
                TrendChartView(sessions: sessions.reversed(), metric: .fillerRate)
            }
            .padding()
            .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
            
            VStack(alignment: .leading, spacing: 4) {
                Text("Words Per Minute")
                    .font(.subheadline.bold())
                    .foregroundColor(.blue)
                TrendChartView(sessions: sessions.reversed(), metric: .wpm)
            }
            .padding()
            .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
            
            VStack(alignment: .leading, spacing: 4) {
                Text("Vocabulary Score")
                    .font(.subheadline.bold())
                    .foregroundColor(.green)
                TrendChartView(sessions: sessions.reversed(), metric: .vocabulary)
            }
            .padding()
            .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
        }
    }
    
    private func fillerBreakdownSection(_ fillers: [AggregateFiller]) -> some View {
        VStack(spacing: 12) {
            Text("Most Used Fillers (All Time)")
                .font(.headline)
                .frame(maxWidth: .infinity, alignment: .leading)
            
            Chart(fillers) { filler in
                BarMark(
                    x: .value("Count", filler.total),
                    y: .value("Word", filler.fillerWord)
                )
                .foregroundStyle(.red.gradient)
            }
            .frame(height: CGFloat(fillers.count * 36))
            .padding()
            .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
        }
    }
    
    private func sessionHistorySection(_ sessions: [Session]) -> some View {
        VStack(spacing: 12) {
            Text("Session History")
                .font(.headline)
                .frame(maxWidth: .infinity, alignment: .leading)
            
            ForEach(sessions) { session in
                HStack {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(session.formattedDate)
                            .font(.subheadline.bold())
                        Text(session.audioFilename ?? "text_input")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                    
                    Spacer()
                    
                    VStack(alignment: .trailing, spacing: 4) {
                        Text("\(Int(session.wpm)) WPM")
                            .font(.subheadline)
                        Text("\(session.fillerCount) fillers")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                    
                    Text(session.durationFormatted)
                        .font(.caption.monospacedDigit())
                        .padding(6)
                        .background(.indigo.opacity(0.1), in: RoundedRectangle(cornerRadius: 6))
                }
                .padding(.vertical, 8)
                if session.id != sessions.last?.id {
                    Divider()
                }
            }
            .padding()
            .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
        }
    }
    
    // MARK: - Helper Views
    
    private func statCard(_ title: String, value: String, icon: String) -> some View {
        VStack(spacing: 8) {
            Image(systemName: icon)
                .font(.title2)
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
    
    private func bestCard(_ title: String, value: String, icon: String, color: Color) -> some View {
        VStack(spacing: 6) {
            Image(systemName: icon)
                .foregroundColor(color)
            Text(value)
                .font(.headline.bold())
            Text(title)
                .font(.caption2)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
    }
    
    // MARK: - Data Loading
    
    private func loadStats() async {
        do {
            let result = try await APIService.shared.fetchDashboardStats()
            await MainActor.run {
                stats = result.totalSessions > 0 ? result : nil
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

#Preview {
    DashboardView()
}
