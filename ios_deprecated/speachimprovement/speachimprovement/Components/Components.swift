import SwiftUI
import Charts

/// Reusable circular gauge for displaying scores (WPM, overall score, etc.)
struct ScoreGauge: View {
    let value: Double
    let maxValue: Double
    let label: String
    let color: Color
    
    init(value: Double, maxValue: Double = 100, label: String, color: Color = .indigo) {
        self.value = value
        self.maxValue = maxValue
        self.label = label
        self.color = color
    }
    
    var progress: Double {
        min(value / maxValue, 1.0)
    }
    
    var body: some View {
        VStack(spacing: 8) {
            ZStack {
                Circle()
                    .stroke(color.opacity(0.15), lineWidth: 10)
                
                Circle()
                    .trim(from: 0, to: progress)
                    .stroke(
                        AngularGradient(
                            colors: [color.opacity(0.6), color],
                            center: .center
                        ),
                        style: StrokeStyle(lineWidth: 10, lineCap: .round)
                    )
                    .rotationEffect(.degrees(-90))
                    .animation(.easeInOut(duration: 0.8), value: progress)
                
                VStack(spacing: 2) {
                    Text("\(Int(value))")
                        .font(.title.bold())
                        .foregroundColor(.primary)
                    if maxValue == 100 {
                        Text("/100")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
            }
            .frame(width: 100, height: 100)
            
            Text(label)
                .font(.caption)
                .foregroundColor(.secondary)
        }
    }
}

/// Horizontal bar chart for filler word breakdown.
struct FillerChartView: View {
    let fillerCounts: [String: Int]
    
    var sortedFillers: [(String, Int)] {
        fillerCounts.sorted { $0.value > $1.value }
    }
    
    var body: some View {
        if sortedFillers.isEmpty {
            ContentUnavailableView(
                "No Fillers Detected",
                systemImage: "checkmark.circle.fill",
                description: Text("Excellent! Keep it up.")
            )
        } else {
            Chart(sortedFillers, id: \.0) { filler, count in
                BarMark(
                    x: .value("Count", count),
                    y: .value("Filler", filler)
                )
                .foregroundStyle(.red.gradient)
                .annotation(position: .trailing) {
                    Text("\(count)")
                        .font(.caption2)
                        .foregroundColor(.secondary)
                }
            }
            .frame(height: CGFloat(sortedFillers.count * 36))
            .chartXAxis(.hidden)
        }
    }
}

/// Line trend chart for session metrics over time.
struct TrendChartView: View {
    let sessions: [Session]
    let metric: Metric
    
    enum Metric {
        case fillerRate, wpm, vocabulary
        
        var label: String {
            switch self {
            case .fillerRate: return "Fillers/min"
            case .wpm: return "WPM"
            case .vocabulary: return "Vocab Score"
            }
        }
        
        var color: Color {
            switch self {
            case .fillerRate: return .red
            case .wpm: return .blue
            case .vocabulary: return .green
            }
        }
    }
    
    var body: some View {
        Chart(sessions) { session in
            LineMark(
                x: .value("Date", session.date),
                y: .value(metric.label, metricValue(for: session))
            )
            .foregroundStyle(metric.color.gradient)
            .interpolationMethod(.catmullRom)
            
            PointMark(
                x: .value("Date", session.date),
                y: .value(metric.label, metricValue(for: session))
            )
            .foregroundStyle(metric.color)
        }
        .frame(height: 200)
    }
    
    private func metricValue(for session: Session) -> Double {
        switch metric {
        case .fillerRate:
            let durationMin = (session.durationSeconds ?? 60) / 60.0
            return durationMin > 0 ? Double(session.fillerCount) / durationMin : 0
        case .wpm:
            return session.wpm
        case .vocabulary:
            return session.vocabularyScore * 100
        }
    }
}

/// Timer display with color-coded background (green/yellow/red).
struct TimerDisplayView: View {
    let elapsed: TimeInterval
    let greenTime: TimeInterval
    let yellowTime: TimeInterval
    let redTime: TimeInterval
    
    var backgroundColor: Color {
        if elapsed < greenTime {
            return .clear
        } else if elapsed < yellowTime {
            return .green
        } else if elapsed < redTime {
            return .orange
        } else {
            return .red
        }
    }
    
    var textColor: Color {
        elapsed < greenTime ? .primary : .white
    }
    
    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 20)
                .fill(backgroundColor.gradient)
                .animation(.easeInOut(duration: 0.3), value: backgroundColor)
            
            Text(formatTime(elapsed))
                .font(.system(size: 64, weight: .bold, design: .monospaced))
                .foregroundColor(textColor)
        }
        .frame(height: 160)
    }
    
    private func formatTime(_ seconds: TimeInterval) -> String {
        let mins = Int(seconds) / 60
        let secs = Int(seconds) % 60
        return "\(mins):\(String(format: "%02d", secs))"
    }
}

#Preview("Score Gauge") {
    HStack(spacing: 24) {
        ScoreGauge(value: 78, label: "Overall", color: .indigo)
        ScoreGauge(value: 135, maxValue: 220, label: "WPM", color: .blue)
        ScoreGauge(value: 72, label: "Vocab", color: .green)
    }
    .padding()
}
