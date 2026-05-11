import Foundation

// MARK: - Session Models

struct Session: Codable, Identifiable {
    let id: Int
    let date: String
    let durationSeconds: Double?
    let audioFilename: String?
    let transcription: String?
    let fillerCount: Int
    let wpm: Double
    let vocabularyScore: Double
    let notes: String?
    let createdAt: String?
    
    // Computed from enriched endpoints
    var fillerRate: Double?
    var fillerDetails: [String: Int]?
    
    enum CodingKeys: String, CodingKey {
        case id, date, transcription, wpm, notes
        case durationSeconds = "duration_seconds"
        case audioFilename = "audio_filename"
        case fillerCount = "filler_count"
        case vocabularyScore = "vocabulary_score"
        case createdAt = "created_at"
        case fillerRate = "filler_rate"
        case fillerDetails = "filler_details"
    }
    
    var formattedDate: String {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        guard let date = formatter.date(from: date) else { return date }
        formatter.dateStyle = .medium
        return formatter.string(from: date)
    }
    
    var durationFormatted: String {
        guard let seconds = durationSeconds, seconds > 0 else { return "0:00" }
        let mins = Int(seconds) / 60
        let secs = Int(seconds) % 60
        return "\(mins):\(String(format: "%02d", secs))"
    }
}

struct SessionListResponse: Codable {
    let total: Int
    let limit: Int
    let offset: Int
    let sessions: [Session]
}

// MARK: - Analysis Models

struct AnalysisResult: Codable {
    let sessionId: Int
    let totalWords: Int
    let durationSeconds: Double
    let durationMinutes: Double
    let fillerCounts: [String: Int]
    let totalFillers: Int
    let fillerRate: Double
    let wpm: Double
    let vocabularyScore: Double
    let pauses: PauseAnalysis
    let overallScore: Double
    let wpmAssessment: String
    let fillerAssessment: String
    let transcription: String
    let highlightedSegments: [HighlightedSegment]
    
    enum CodingKeys: String, CodingKey {
        case wpm, transcription, pauses
        case sessionId = "session_id"
        case totalWords = "total_words"
        case durationSeconds = "duration_seconds"
        case durationMinutes = "duration_minutes"
        case fillerCounts = "filler_counts"
        case totalFillers = "total_fillers"
        case fillerRate = "filler_rate"
        case vocabularyScore = "vocabulary_score"
        case overallScore = "overall_score"
        case wpmAssessment = "wpm_assessment"
        case fillerAssessment = "filler_assessment"
        case highlightedSegments = "highlighted_segments"
    }
}

struct PauseAnalysis: Codable {
    let estimatedNaturalPauses: Int
    let estimatedPauseTimeSeconds: Double
    let estimatedLongPauses: Int
    let note: String
    
    enum CodingKeys: String, CodingKey {
        case note
        case estimatedNaturalPauses = "estimated_natural_pauses"
        case estimatedPauseTimeSeconds = "estimated_pause_time_seconds"
        case estimatedLongPauses = "estimated_long_pauses"
    }
}

struct HighlightedSegment: Codable, Identifiable {
    let text: String
    let isFiller: Bool
    
    var id: String { text + String(isFiller) }
    
    enum CodingKeys: String, CodingKey {
        case text
        case isFiller = "is_filler"
    }
}

// MARK: - Dashboard Models

struct DashboardStats: Codable {
    let totalSessions: Int
    let latestSession: Session?
    let oldestSession: Session?
    let fillerImprovementPct: Double?
    let personalBests: PersonalBests?
    let aggregateFillers: [AggregateFiller]
    let sessions: [Session]
    
    enum CodingKeys: String, CodingKey {
        case sessions
        case totalSessions = "total_sessions"
        case latestSession = "latest_session"
        case oldestSession = "oldest_session"
        case fillerImprovementPct = "filler_improvement_pct"
        case personalBests = "personal_bests"
        case aggregateFillers = "aggregate_fillers"
    }
}

struct PersonalBests: Codable {
    let bestWpm: Double?
    let fewestFillers: Int?
    let bestVocab: Double?
    
    enum CodingKeys: String, CodingKey {
        case bestWpm = "best_wpm"
        case fewestFillers = "fewest_fillers"
        case bestVocab = "best_vocab"
    }
}

struct AggregateFiller: Codable, Identifiable {
    let fillerWord: String
    let total: Int
    
    var id: String { fillerWord }
    
    enum CodingKeys: String, CodingKey {
        case fillerWord = "filler_word"
        case total
    }
}

// MARK: - Coaching Models

struct CoachingFeedback: Codable {
    let summary: String
    let overallScore: Double
    let focusAreas: [String]
    let tips: [String]
    let method: String
    
    enum CodingKeys: String, CodingKey {
        case summary, tips, method
        case overallScore = "overall_score"
        case focusAreas = "focus_areas"
    }
}

// MARK: - Pathways Models

struct PathwaySummary: Codable, Identifiable {
    let name: String
    let description: String
    let totalProjects: Int
    let completedProjects: Int
    let progress: Double
    
    var id: String { name }
    
    enum CodingKeys: String, CodingKey {
        case name, description, progress
        case totalProjects = "total_projects"
        case completedProjects = "completed_projects"
    }
}

struct PathwayDetail: Codable {
    let name: String
    let description: String
    let totalProjects: Int
    let completedProjects: Int
    let progress: Double
    let projects: [PathwayProject]
    
    enum CodingKeys: String, CodingKey {
        case name, description, progress, projects
        case totalProjects = "total_projects"
        case completedProjects = "completed_projects"
    }
}

struct PathwayProject: Codable, Identifiable {
    let number: Int
    let name: String
    let level: Int
    let objective: String
    var completed: Bool
    let completedDate: String?
    
    var id: Int { number }
    
    enum CodingKeys: String, CodingKey {
        case number, name, level, objective, completed
        case completedDate = "completed_date"
    }
}

struct PathwayListResponse: Codable {
    let paths: [PathwaySummary]
}

// MARK: - Outline Models

struct SpeechOutline: Codable, Identifiable {
    let id: Int
    let title: String
    let opening: String?
    let point1: String?
    let point2: String?
    let point3: String?
    let conclusion: String?
    let cta: String?
    let createdAt: String?
    var wordCount: Int?
    var estimatedTime: String?
    
    enum CodingKeys: String, CodingKey {
        case id, title, opening, point1, point2, point3, conclusion, cta
        case createdAt = "created_at"
        case wordCount = "word_count"
        case estimatedTime = "estimated_time"
    }
}

struct OutlineListResponse: Codable {
    let outlines: [SpeechOutline]
}

// MARK: - Meeting Models

struct MeetingRole: Codable, Identifiable {
    let role: String
    let description: String
    
    var id: String { role }
}

struct MeetingRolesResponse: Codable {
    let roles: [MeetingRole]
}

struct TopicResponse: Codable {
    let topic: String
}

struct TopicsListResponse: Codable {
    let topics: [String]
    let total: Int
}
