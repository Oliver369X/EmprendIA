import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, TextInput } from 'react-native';
import { useAPI } from '../services/api';
import { profileAPI } from '../services/api';
import Icon from 'react-native-vector-icons/MaterialIcons';

export default function ProfileScreen() {
  const { user } = useAPI();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const data = await profileAPI.getProfile(user?.id || 'temp_user');
      setProfile(data);
    } catch (error) {
      console.error('Error cargando perfil:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.container}>
        <Text>Cargando...</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Icon name="person" size={64} color="#4A90E2" />
        <Text style={styles.name}>{profile?.full_name || user?.phone || 'Usuario'}</Text>
        <Text style={styles.phone}>{user?.phone}</Text>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Mis Emprendimientos</Text>
        {profile?.enterprises?.map((enterprise) => (
          <View key={enterprise.id} style={styles.enterpriseCard}>
            <Text style={styles.enterpriseName}>{enterprise.name}</Text>
            <Text style={styles.enterpriseType}>{enterprise.business_type}</Text>
            <Text style={styles.enterpriseCity}>{enterprise.city}</Text>
          </View>
        ))}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Estadísticas</Text>
        <View style={styles.statsGrid}>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>{profile?.total_queries || 0}</Text>
            <Text style={styles.statLabel}>Consultas</Text>
          </View>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>{profile?.total_conversations || 0}</Text>
            <Text style={styles.statLabel}>Conversaciones</Text>
          </View>
          <View style={styles.statCard}>
            <Text style={styles.statValue}>{profile?.communities_joined || 0}</Text>
            <Text style={styles.statLabel}>Comunidades</Text>
          </View>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    backgroundColor: '#fff',
    padding: 24,
    alignItems: 'center',
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  name: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginTop: 12,
  },
  phone: {
    fontSize: 16,
    color: '#666',
    marginTop: 4,
  },
  section: {
    padding: 20,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 16,
  },
  enterpriseCard: {
    backgroundColor: '#fff',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
  },
  enterpriseName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  enterpriseType: {
    fontSize: 14,
    color: '#666',
    marginTop: 4,
  },
  enterpriseCity: {
    fontSize: 14,
    color: '#666',
    marginTop: 4,
  },
  statsGrid: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  statCard: {
    flex: 1,
    backgroundColor: '#fff',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginHorizontal: 4,
  },
  statValue: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#4A90E2',
  },
  statLabel: {
    fontSize: 14,
    color: '#666',
    marginTop: 4,
  },
});



