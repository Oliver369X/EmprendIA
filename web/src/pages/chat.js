import { useState, useEffect, useRef } from 'react';
import Head from 'next/head';
import {
  Container,
  Box,
  Paper,
  TextField,
  IconButton,
  Typography,
  AppBar,
  Toolbar,
  Button,
  CircularProgress,
  Chip,
} from '@mui/material';
import {
  Send as SendIcon,
  Mic as MicIcon,
  VolumeUp as VolumeUpIcon,
  ArrowBack as ArrowBackIcon,
} from '@mui/icons-material';
import { useRouter } from 'next/router';
import { conversationAPI, audioAPI } from '../lib/api';

export default function Chat() {
  const router = useRouter();
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    createConversation();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const createConversation = async () => {
    try {
      const conv = await conversationAPI.createConversation(
        'web_user_' + Date.now(),
        'Nueva conversación web'
      );
      setConversationId(conv.id);
    } catch (error) {
      console.error('Error creando conversación:', error);
      // Usar ID temporal si falla
      const tempId = 'temp_' + Date.now();
      setConversationId(tempId);
      console.log('Usando conversación temporal:', tempId);
    }
  };

  const sendMessage = async () => {
    if (!inputText.trim() || loading) return;

    const userMessage = {
      id: Date.now(),
      text: inputText,
      sender: 'user',
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputText('');
    setLoading(true);

    try {
      const response = await conversationAPI.sendMessage(conversationId, inputText);

      // Manejar respuesta del backend
      let responseText = '';
      let agentsUsed = [];

      if (response.response) {
        responseText = response.response;
      } else if (response.message) {
        responseText = response.message;
      } else if (typeof response === 'string') {
        responseText = response;
      } else {
        responseText = 'Respuesta procesada correctamente';
      }

      if (response.agents_used) {
        agentsUsed = response.agents_used;
      } else if (response.agents) {
        agentsUsed = response.agents;
      }

      const agentMessage = {
        id: response.id || `msg_${Date.now()}`,
        text: responseText,
        sender: 'agent',
        timestamp: response.timestamp || new Date().toISOString(),
        agents: agentsUsed,
      };

      setMessages((prev) => [...prev, agentMessage]);
    } catch (error) {
      console.error('Error enviando mensaje:', error);
      const errorMessage = {
        id: `error_${Date.now()}`,
        text: error.response?.data?.detail || 'Error al procesar tu consulta. Por favor intenta de nuevo.',
        sender: 'system',
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const playAudio = async (text) => {
    try {
      const audioBlob = await audioAPI.textToSpeech(text);
      const audioUrl = URL.createObjectURL(audioBlob);
      const audio = new Audio(audioUrl);
      audio.play();
    } catch (error) {
      console.error('Error reproduciendo audio:', error);
    }
  };

  return (
    <>
      <Head>
        <title>Chat - Bolivia Emprendedores</title>
      </Head>

      <AppBar position="static" sx={{ bgcolor: '#4A90E2' }}>
        <Toolbar>
          <IconButton
            edge="start"
            color="inherit"
            onClick={() => router.push('/')}
            sx={{ mr: 2 }}
          >
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Chat con Asistente
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="md" sx={{ height: 'calc(100vh - 140px)', display: 'flex', flexDirection: 'column', py: 2 }}>
        <Box sx={{ flexGrow: 1, overflow: 'auto', mb: 2 }}>
          {messages.map((message) => (
            <Box
              key={message.id}
              sx={{
                display: 'flex',
                justifyContent: message.sender === 'user' ? 'flex-end' : 'flex-start',
                mb: 2,
              }}
            >
              <Paper
                sx={{
                  p: 2,
                  maxWidth: '70%',
                  bgcolor: message.sender === 'user' ? '#4A90E2' : '#f5f5f5',
                  color: message.sender === 'user' ? 'white' : 'black',
                }}
              >
                <Typography variant="body1">{message.text}</Typography>
                {message.agents && message.agents.length > 0 && (
                  <Box sx={{ mt: 1, display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                    {message.agents.map((agent, idx) => (
                      <Chip
                        key={idx}
                        label={agent}
                        size="small"
                        sx={{ bgcolor: 'rgba(255,255,255,0.2)' }}
                      />
                    ))}
                  </Box>
                )}
                {message.sender === 'agent' && (
                  <IconButton
                    size="small"
                    onClick={() => playAudio(message.text)}
                    sx={{ mt: 1, color: 'inherit' }}
                  >
                    <VolumeUpIcon fontSize="small" />
                  </IconButton>
                )}
                <Typography variant="caption" display="block" sx={{ mt: 1, opacity: 0.7 }}>
                  {new Date(message.timestamp).toLocaleTimeString()}
                </Typography>
              </Paper>
            </Box>
          ))}
          <div ref={messagesEndRef} />
        </Box>

        <Paper sx={{ p: 2 }}>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <TextField
              fullWidth
              multiline
              maxRows={4}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Escribe tu consulta..."
              disabled={loading}
            />
            <IconButton
              color="primary"
              onClick={sendMessage}
              disabled={loading || !inputText.trim()}
              sx={{ bgcolor: '#4A90E2', color: 'white', '&:hover': { bgcolor: '#3A7BC2' } }}
            >
              {loading ? <CircularProgress size={24} color="inherit" /> : <SendIcon />}
            </IconButton>
            <IconButton
              color="success"
              sx={{ bgcolor: '#50C878', color: 'white', '&:hover': { bgcolor: '#40B868' } }}
            >
              <MicIcon />
            </IconButton>
          </Box>
        </Paper>
      </Container>
    </>
  );
}

