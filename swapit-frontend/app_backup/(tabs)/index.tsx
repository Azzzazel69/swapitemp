import React from 'react';
import { View } from 'react-native';
import Navigation from '../../navigation';
import { AuthProvider } from '../../hooks/useAuth';

export default function HomeScreen() {
  return (
    <View style={{ flex: 1 }}>
      <AuthProvider>
        <Navigation />
      </AuthProvider>
    </View>
  );
}

