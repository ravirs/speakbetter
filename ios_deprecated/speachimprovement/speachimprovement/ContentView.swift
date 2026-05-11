//
//  ContentView.swift
//  speachimprovement
//
//  SpeakBetter — Tab-based root navigation.
//

import SwiftUI

/// Root view with tab-based navigation matching the 6 features.
struct ContentView: View {
    @State private var selectedTab = 0

    var body: some View {
        TabView(selection: $selectedTab) {
            RecordView()
                .tabItem {
                    Label("Record", systemImage: "mic.fill")
                }
                .tag(0)

            DashboardView()
                .tabItem {
                    Label("Dashboard", systemImage: "chart.line.uptrend.xyaxis")
                }
                .tag(1)

            CoachingView()
                .tabItem {
                    Label("Coach", systemImage: "brain.head.profile")
                }
                .tag(2)

            PathwaysView()
                .tabItem {
                    Label("Pathways", systemImage: "map.fill")
                }
                .tag(3)

            MeetingView()
                .tabItem {
                    Label("Meeting", systemImage: "person.3.fill")
                }
                .tag(4)

            PrepView()
                .tabItem {
                    Label("Prep", systemImage: "doc.text.fill")
                }
                .tag(5)
        }
        .tint(.indigo)
    }
}

#Preview {
    ContentView()
}
