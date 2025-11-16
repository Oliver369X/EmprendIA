import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  TextInput,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
} from 'react-native';
import { useAPI } from '../services/api';
import { queryAPI, conversationAPI, audioAPI } from '../services/api';
import { Audio } from 'expo-av';
import Icon from 'react-native-vector-icons/MaterialIcons';

export default function ChatScreen({ route }) {
  const { user } = useAPI();
  const { conversationId } = route.params || {};
  
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  const [sendingAudio, setSendingAudio] = useState(false);
  const [currentConversationId, setCurrentConversationId] = useState(conversationId);
  const flatListRef = useRef(null);

  useEffect(() => {
    if (currentConversationId) {
      loadMessages();
    } else {
      createNewConversation();
    }
  }, [currentConversationId]);

  const createNewConversation = async () => {
    try {
      const conversation = await conversationAPI.createConversation(
        user?.id || 'temp_user',
        'Nueva conversación'
      );
      setCurrentConversationId(conversation.id);
    } catch (error) {
      console.error('Error creando conversación:', error);
    }
  };

  const loadMessages = async () => {
    if (!currentConversationId) return;
    
    try {
      const data = await conversationAPI.getMessages(currentConversationId);
      setMessages(data.messages || []);
    } catch (error) {
      console.error('Error cargando mensajes:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputText.trim() || loading) return;

    const userMessage = {
      id: Date.now().toString(),
      text: inputText,
      sender: 'user',
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setLoading(true);

    try {
      // Enviar mensaje a la conversación
      const response = await conversationAPI.sendMessage(
        currentConversationId,
        inputText
      );

      // Agregar respuesta del agente
      const agentMessage = {
        id: response.id || Date.now().toString(),
        text: response.response || response.message,
        sender: 'agent',
        timestamp: response.timestamp || new Date().toISOString(),
        agents: response.agent_insights ? Object.keys(response.agent_insights) : [],
      };

      setMessages(prev => [...prev, agentMessage]);
    } catch (error) {
      console.error('Error enviando mensaje:', error);
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        text: 'Error al procesar tu consulta. Intenta de nuevo.',
        sender: 'system',
        timestamp: new Date().toISOString(),
      }]);
    } finally {
      setLoading(false);
    }
  };

  const sendWithAudio = async () => {
    if (!inputText.trim() || sendingAudio) return;

    setSendingAudio(true);
    try {
      const audioBlob = await audioAPI.queryWithAudio(
        inputText,
        user?.id || 'temp_user'
      );
      
      // Reproducir audio
      const { sound } = await Audio.Sound.createAsync(
        { uri: URL.createObjectURL(audioBlob) },
        { shouldPlay: true }
      );
      
      await sound.playAsync();
    } catch (error) {
      console.error('Error con audio:', error);
    } finally {
      setSendingAudio(false);
    }
  };

  const renderMessage = ({ item }) => {
    const isUser = item.sender === 'user';
    
    return (
      <View style={[
        styles.messageContainer,
        isUser ? styles.userMessage : styles.agentMessage
      ]}>
        <Text style={styles.messageText}>{item.text}</Text>
        {item.agents && item.agents.length > 0 && (
          <Text style={styles.agentsText}>
            Agentes: {item.agents.join(', ')}
          </Text>
        )}
        <Text style={styles.timestamp}>
          {new Date(item.timestamp).toLocaleTimeString()}
        </Text>
      </View>
    );
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <FlatList
        ref={flatListRef}
        data={messages}
        renderItem={renderMessage}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.messagesList}
        onContentSizeChange={() => flatListRef.current?.scrollToEnd()}
      />

      <View style={styles.inputContainer}>
        <TextInput
          style={styles.input}
          value={inputText}
          onChangeText={setInputText}
          placeholder="Escribe tu consulta..."
          multiline
          maxLength={500}
        />
        <TouchableOpacity
          style={[styles.sendButton, loading && styles.sendButtonDisabled]}
          onPress={sendMessage}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Icon name="send" size={24} color="#fff" />
          )}
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.audioButton, sendingAudio && styles.sendButtonDisabled]}
          onPress={sendWithAudio}
          disabled={sendingAudio}
        >
          {sendingAudio ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Icon name="mic" size={24} color="#fff" />
          )}
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  messagesList: {
    padding: 16,
  },
  messageContainer: {
    padding: 12,
    borderRadius: 12,
    marginBottom: 8,
    maxWidth: '80%',
  },
  userMessage: {
    alignSelf: 'flex-end',
    backgroundColor: '#4A90E2',
  },
  agentMessage: {
    alignSelf: 'flex-start',
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#e0e0e0',
  },
  messageText: {
    fontSize: 16,
    color: '#333',
  },
  agentsText: {
    fontSize: 12,
    color: '#666',
    marginTop: 4,
    fontStyle: 'italic',
  },
  timestamp: {
    fontSize: 10,
    color: '#999',
    marginTop: 4,
  },
  inputContainer: {
    flexDirection: 'row',
    padding: 12,
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: '#e0e0e0',
    alignItems: 'center',
  },
  input: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#e0e0e0',
    borderRadius: 20,
    paddingHorizontal: 16,
    paddingVertical: 8,
    marginRight: 8,
    maxHeight: 100,
  },
  sendButton: {
    backgroundColor: '#4A90E2',
    borderRadius: 20,
    width: 40,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 8,
  },
  audioButton: {
    backgroundColor: '#50C878',
    borderRadius: 20,
    width: 40,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
  },
  sendButtonDisabled: {
    opacity: 0.5,
  },
});



