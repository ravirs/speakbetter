import SwiftUI

/// Tab 4: Pathways Tracker — Toastmasters Pathways with project checklists.
struct PathwaysView: View {
    @State private var pathways: [PathwaySummary] = []
    @State private var selectedPath: String?
    @State private var pathDetail: PathwayDetail?
    @State private var isLoading = true
    @State private var isLoadingDetail = false
    
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 20) {
                    if isLoading {
                        ProgressView("Loading pathways...")
                    } else {
                        pathPicker
                        
                        if isLoadingDetail {
                            ProgressView("Loading path...")
                        } else if let detail = pathDetail {
                            pathDetailView(detail)
                        }
                    }
                }
                .padding()
            }
            .navigationTitle("Pathways Tracker")
            .task { await loadPathways() }
        }
    }
    
    // MARK: - Path Picker
    
    private var pathPicker: some View {
        VStack(spacing: 12) {
            Text("Select Your Path")
                .font(.headline)
            
            Picker("Path", selection: $selectedPath) {
                Text("Choose a path...").tag(nil as String?)
                ForEach(pathways) { path in
                    Text(path.name).tag(path.name as String?)
                }
            }
            .pickerStyle(.menu)
            .onChange(of: selectedPath) { _, newValue in
                if let name = newValue {
                    Task { await loadPathDetail(name) }
                }
            }
        }
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
    }
    
    // MARK: - Path Detail
    
    private func pathDetailView(_ detail: PathwayDetail) -> some View {
        VStack(spacing: 16) {
            // Description
            Text(detail.description)
                .font(.subheadline)
                .foregroundColor(.secondary)
            
            // Progress
            VStack(spacing: 8) {
                ProgressView(value: detail.progress)
                    .tint(.indigo)
                    .scaleEffect(y: 2)
                
                Text("\(detail.completedProjects)/\(detail.totalProjects) projects completed (\(Int(detail.progress * 100))%)")
                    .font(.subheadline.bold())
            }
            .padding()
            .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
            
            // Projects by level
            let levels = Dictionary(grouping: detail.projects) { $0.level }
            
            ForEach(levels.keys.sorted(), id: \.self) { level in
                VStack(alignment: .leading, spacing: 8) {
                    Text("Level \(level)")
                        .font(.title3.bold())
                        .padding(.top, 4)
                    
                    ForEach(levels[level] ?? []) { project in
                        projectRow(project, pathName: detail.name)
                    }
                }
            }
        }
    }
    
    private func projectRow(_ project: PathwayProject, pathName: String) -> some View {
        HStack(alignment: .top, spacing: 12) {
            Button {
                toggleProject(pathName: pathName, project: project)
            } label: {
                Image(systemName: project.completed ? "checkmark.circle.fill" : "circle")
                    .font(.title2)
                    .foregroundColor(project.completed ? .green : .secondary)
            }
            
            VStack(alignment: .leading, spacing: 4) {
                HStack {
                    Text("Project \(project.number)")
                        .font(.caption.bold())
                        .foregroundColor(.indigo)
                    if project.completed {
                        Text("✓ Completed")
                            .font(.caption2)
                            .foregroundColor(.green)
                    }
                }
                
                Text(project.name)
                    .font(.subheadline.bold())
                    .strikethrough(project.completed, color: .secondary)
                
                Text(project.objective)
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            Spacer()
        }
        .padding()
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 12))
    }
    
    // MARK: - Actions
    
    private func loadPathways() async {
        do {
            let result = try await APIService.shared.fetchPathways()
            await MainActor.run {
                pathways = result.paths
                isLoading = false
                // Auto-select first path
                if selectedPath == nil, let first = pathways.first {
                    selectedPath = first.name
                    Task { await loadPathDetail(first.name) }
                }
            }
        } catch {
            await MainActor.run { isLoading = false }
        }
    }
    
    private func loadPathDetail(_ name: String) async {
        await MainActor.run { isLoadingDetail = true }
        do {
            let detail = try await APIService.shared.fetchPathwayDetail(name: name)
            await MainActor.run {
                pathDetail = detail
                isLoadingDetail = false
            }
        } catch {
            await MainActor.run { isLoadingDetail = false }
        }
    }
    
    private func toggleProject(pathName: String, project: PathwayProject) {
        Task {
            do {
                try await APIService.shared.toggleProject(
                    pathName: pathName,
                    projectNumber: project.number,
                    completed: !project.completed
                )
                await loadPathDetail(pathName)
            } catch {
                // Handle error silently or show alert
            }
        }
    }
}

#Preview {
    PathwaysView()
}
