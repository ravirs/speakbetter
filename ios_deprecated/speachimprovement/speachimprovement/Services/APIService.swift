import Foundation

/// Centralized HTTP client for communicating with the SpeakBetter FastAPI backend.
@Observable
class APIService {
    
    // MARK: - Configuration
    
    /// Base URL for the backend. Uses localhost for Simulator, deployed URL for production.
    #if DEBUG
    static let baseURL = "http://localhost:8000"
    #else
    static let baseURL = "https://speakbetter-wp9c.onrender.com"
    #endif
    
    static let shared = APIService()
    
    private let decoder: JSONDecoder = {
        let d = JSONDecoder()
        return d
    }()
    
    // MARK: - Speech Analysis
    
    /// Analyze speech from text input.
    func analyzeText(text: String, durationSeconds: Double, notes: String = "") async throws -> AnalysisResult {
        let url = URL(string: "\(Self.baseURL)/api/speech/analyze-text")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body: [String: Any] = [
            "text": text,
            "duration_seconds": durationSeconds,
            "notes": notes,
        ]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, response) = try await URLSession.shared.data(for: request)
        try checkResponse(response)
        return try decoder.decode(AnalysisResult.self, from: data)
    }
    
    /// Upload audio file for transcription + analysis.
    func analyzeAudio(audioData: Data, filename: String, notes: String = "") async throws -> AnalysisResult {
        let url = URL(string: "\(Self.baseURL)/api/speech/analyze")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        
        let boundary = UUID().uuidString
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")
        
        var body = Data()
        // Audio file part
        body.append("--\(boundary)\r\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\"audio\"; filename=\"\(filename)\"\r\n".data(using: .utf8)!)
        body.append("Content-Type: audio/wav\r\n\r\n".data(using: .utf8)!)
        body.append(audioData)
        body.append("\r\n".data(using: .utf8)!)
        // Notes field
        body.append("--\(boundary)\r\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\"notes\"\r\n\r\n".data(using: .utf8)!)
        body.append(notes.data(using: .utf8)!)
        body.append("\r\n".data(using: .utf8)!)
        body.append("--\(boundary)--\r\n".data(using: .utf8)!)
        
        request.httpBody = body
        
        let (data, response) = try await URLSession.shared.data(for: request)
        try checkResponse(response)
        return try decoder.decode(AnalysisResult.self, from: data)
    }
    
    // MARK: - Sessions
    
    /// Fetch all sessions.
    func fetchSessions(limit: Int = 50, offset: Int = 0) async throws -> SessionListResponse {
        let url = URL(string: "\(Self.baseURL)/api/sessions/?limit=\(limit)&offset=\(offset)")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        return try decoder.decode(SessionListResponse.self, from: data)
    }
    
    /// Fetch dashboard stats.
    func fetchDashboardStats() async throws -> DashboardStats {
        let url = URL(string: "\(Self.baseURL)/api/sessions/stats")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        return try decoder.decode(DashboardStats.self, from: data)
    }
    
    /// Fetch a single session detail.
    func fetchSession(id: Int) async throws -> Session {
        let url = URL(string: "\(Self.baseURL)/api/sessions/\(id)")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        return try decoder.decode(Session.self, from: data)
    }
    
    // MARK: - Coaching
    
    /// Get coaching feedback for a session.
    func fetchCoaching(sessionId: Int) async throws -> CoachingFeedback {
        let url = URL(string: "\(Self.baseURL)/api/coaching/\(sessionId)")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        
        let (data, response) = try await URLSession.shared.data(for: request)
        try checkResponse(response)
        return try decoder.decode(CoachingFeedback.self, from: data)
    }
    
    // MARK: - Pathways
    
    /// List all pathways.
    func fetchPathways() async throws -> PathwayListResponse {
        let url = URL(string: "\(Self.baseURL)/api/pathways/")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        return try decoder.decode(PathwayListResponse.self, from: data)
    }
    
    /// Get pathway detail with projects.
    func fetchPathwayDetail(name: String) async throws -> PathwayDetail {
        let encodedName = name.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? name
        let url = URL(string: "\(Self.baseURL)/api/pathways/\(encodedName)")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        return try decoder.decode(PathwayDetail.self, from: data)
    }
    
    /// Toggle project completion.
    func toggleProject(pathName: String, projectNumber: Int, completed: Bool) async throws {
        let encodedName = pathName.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? pathName
        let url = URL(string: "\(Self.baseURL)/api/pathways/\(encodedName)/\(projectNumber)")!
        var request = URLRequest(url: url)
        request.httpMethod = "PUT"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONSerialization.data(withJSONObject: ["completed": completed])
        
        let (_, response) = try await URLSession.shared.data(for: request)
        try checkResponse(response)
    }
    
    // MARK: - Outlines
    
    /// List all outlines.
    func fetchOutlines() async throws -> OutlineListResponse {
        let url = URL(string: "\(Self.baseURL)/api/outlines/")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        return try decoder.decode(OutlineListResponse.self, from: data)
    }
    
    /// Create an outline.
    func createOutline(title: String, opening: String, point1: String, point2: String, point3: String, conclusion: String, cta: String) async throws {
        let url = URL(string: "\(Self.baseURL)/api/outlines/")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body: [String: String] = [
            "title": title, "opening": opening,
            "point1": point1, "point2": point2, "point3": point3,
            "conclusion": conclusion, "cta": cta,
        ]
        request.httpBody = try JSONEncoder().encode(body)
        
        let (_, response) = try await URLSession.shared.data(for: request)
        try checkResponse(response)
    }
    
    /// Delete an outline.
    func deleteOutline(id: Int) async throws {
        let url = URL(string: "\(Self.baseURL)/api/outlines/\(id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        
        let (_, response) = try await URLSession.shared.data(for: request)
        try checkResponse(response)
    }
    
    // MARK: - Meeting
    
    /// Get a random table topic.
    func fetchRandomTopic() async throws -> String {
        let url = URL(string: "\(Self.baseURL)/api/meeting/topics?random=true")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        let result = try decoder.decode(TopicResponse.self, from: data)
        return result.topic
    }
    
    /// Get all meeting roles.
    func fetchMeetingRoles() async throws -> [MeetingRole] {
        let url = URL(string: "\(Self.baseURL)/api/meeting/roles")!
        let (data, response) = try await URLSession.shared.data(from: url)
        try checkResponse(response)
        let result = try decoder.decode(MeetingRolesResponse.self, from: data)
        return result.roles
    }
    
    // MARK: - Helpers
    
    private func checkResponse(_ response: URLResponse) throws {
        guard let http = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        guard (200...299).contains(http.statusCode) else {
            throw APIError.serverError(statusCode: http.statusCode)
        }
    }
}

enum APIError: LocalizedError {
    case invalidResponse
    case serverError(statusCode: Int)
    
    var errorDescription: String? {
        switch self {
        case .invalidResponse:
            return "Invalid response from server"
        case .serverError(let code):
            return "Server error (HTTP \(code))"
        }
    }
}
