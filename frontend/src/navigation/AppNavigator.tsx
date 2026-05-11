import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { NavigationContainer } from '@react-navigation/native';
import { Mic, LayoutDashboard, UserCheck, Route, Users, GraduationCap } from 'lucide-react-native';

import RecordScreen from '../screens/RecordScreen';
import DashboardScreen from '../screens/DashboardScreen';
import CoachingScreen from '../screens/CoachingScreen';
import PathwaysScreen from '../screens/PathwaysScreen';
import MeetingScreen from '../screens/MeetingScreen';
import PrepScreen from '../screens/PrepScreen';

const Tab = createBottomTabNavigator();

export default function AppNavigator() {
  return (
    <NavigationContainer>
      <Tab.Navigator
        screenOptions={({ route }) => ({
          tabBarIcon: ({ color, size }) => {
            switch (route.name) {
              case 'Record': return <Mic color={color} size={size} />;
              case 'Dashboard': return <LayoutDashboard color={color} size={size} />;
              case 'Coach': return <UserCheck color={color} size={size} />;
              case 'Pathways': return <Route color={color} size={size} />;
              case 'Meeting': return <Users color={color} size={size} />;
              case 'Prep': return <GraduationCap color={color} size={size} />;
              default: return null;
            }
          },
          tabBarActiveTintColor: '#007AFF',
          tabBarInactiveTintColor: 'gray',
        })}
      >
        <Tab.Screen name="Record" component={RecordScreen} />
        <Tab.Screen name="Dashboard" component={DashboardScreen} />
        <Tab.Screen name="Coach" component={CoachingScreen} />
        <Tab.Screen name="Pathways" component={PathwaysScreen} />
        <Tab.Screen name="Meeting" component={MeetingScreen} />
        <Tab.Screen name="Prep" component={PrepScreen} />
      </Tab.Navigator>
    </NavigationContainer>
  );
}
