import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, FlatList, TouchableOpacity } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { queryAPI } from '../services/api';
import { useAPI } from '../services/api';
import Icon from 'react-native-vector-icons/MaterialIcons';

export default function HistoryScreen() {
  const navigation = useNavigation();
  const { user } = useAPI();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      const data = await queryAPI.getHistory(user?.id || 'temp_user');
      setHistory(data.history || []);
    } catch (error) {
      console.error('Error cargando historial:', error);
    } finally {
      setLoading(false);
    }
  };

  const renderHistoryItem = ({ item }) => (
    <TouchableOpacity
      style={styles.historyItem}
      onPress={() => navigation.navigate('Chat', { conversationId: item.id })}
    >
      <View style={styles.historyHeader}>
        <Icon name="chat" size={24} color="#4A90E2" />
        <View style={styles.historyInfo}>
          <Text style={styles.historyQuery} numberOfLines={2}>
            {item.query}
          </Text>
          <Text style={styles.historyDate}>
            {new Date(item.timestamp).toLocaleDateString()}
          </Text>
        </View>
      </View>
      {item.agents && item.agents.length > 0 && (
        <View style={styles.agentsContainer}>
          {item.agents.map((agent, index) => (
            <View key={index} style={styles.agentTag}>
              <Text style={styles.agentTagText}>{agent}</Text>
            </View>
          ))}
        </View>
      )}
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={history}
        renderItem={renderHistoryItem}
        keyExtractor={(item, index) => item.id || index.toString()}
        contentContainerStyle={styles.list}
        refreshing={loading}
        onRefresh={loadHistory}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  list: {
    padding: 16,
  },
  historyItem: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  historyHeader: {
    flexDirection: 'row',
    alignItems: 'flex-start',
  },
  historyInfo: {
    flex: 1,
    marginLeft: 12,
  },
  historyQuery: {
    fontSize: 16,
    color: '#333',
    marginBottom: 4,
  },
  historyDate: {
    fontSize: 12,
    color: '#666',
  },
  agentsContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    marginTop: 8,
  },
  agentTag: {
    backgroundColor: '#E3F2FD',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    marginRight: 8,
    marginTop: 4,
  },
  agentTagText: {
    fontSize: 12,
    color: '#4A90E2',
  },
});



