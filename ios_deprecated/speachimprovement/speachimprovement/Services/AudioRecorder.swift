import Foundation
import AVFoundation

/// Manages audio recording using AVFoundation.
@Observable
class AudioRecorder: NSObject {
    
    var isRecording = false
    var recordingURL: URL?
    var recordingDuration: TimeInterval = 0
    var audioLevel: Float = 0
    
    private var audioRecorder: AVAudioRecorder?
    private var timer: Timer?
    private var startTime: Date?
    
    /// Start recording audio.
    func startRecording() throws {
        let session = AVAudioSession.sharedInstance()
        try session.setCategory(.playAndRecord, mode: .default)
        try session.setActive(true)
        
        let documentsPath = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        let filename = "speech_\(Date().timeIntervalSince1970).wav"
        let fileURL = documentsPath.appendingPathComponent(filename)
        
        let settings: [String: Any] = [
            AVFormatIDKey: Int(kAudioFormatLinearPCM),
            AVSampleRateKey: 44100.0,
            AVNumberOfChannelsKey: 1,
            AVLinearPCMBitDepthKey: 16,
            AVLinearPCMIsFloatKey: false,
            AVLinearPCMIsBigEndianKey: false,
            AVEncoderAudioQualityKey: AVAudioQuality.high.rawValue,
        ]
        
        audioRecorder = try AVAudioRecorder(url: fileURL, settings: settings)
        audioRecorder?.isMeteringEnabled = true
        audioRecorder?.delegate = self
        audioRecorder?.record()
        
        recordingURL = fileURL
        isRecording = true
        startTime = Date()
        recordingDuration = 0
        
        // Update duration and audio level periodically
        timer = Timer.scheduledTimer(withTimeInterval: 0.1, repeats: true) { [weak self] _ in
            guard let self = self, let start = self.startTime else { return }
            self.recordingDuration = Date().timeIntervalSince(start)
            self.audioRecorder?.updateMeters()
            self.audioLevel = self.audioRecorder?.averagePower(forChannel: 0) ?? -160
        }
    }
    
    /// Stop recording and return the audio data.
    func stopRecording() -> (data: Data, filename: String)? {
        timer?.invalidate()
        timer = nil
        audioRecorder?.stop()
        isRecording = false
        
        guard let url = recordingURL, let data = try? Data(contentsOf: url) else {
            return nil
        }
        
        return (data: data, filename: url.lastPathComponent)
    }
    
    /// Format duration as MM:SS.
    static func formatDuration(_ seconds: TimeInterval) -> String {
        let mins = Int(seconds) / 60
        let secs = Int(seconds) % 60
        return "\(mins):\(String(format: "%02d", secs))"
    }
}

extension AudioRecorder: AVAudioRecorderDelegate {
    func audioRecorderDidFinishRecording(_ recorder: AVAudioRecorder, successfully flag: Bool) {
        isRecording = false
    }
}
