import { useState, useEffect } from 'react';
import Head from 'next/head';
import { 
  Container, 
  Box, 
  Typography, 
  Grid, 
  Card, 
  CardContent, 
  CardActions, 
  Button,
  AppBar,
  Toolbar,
  IconButton
} from '@mui/material';
import {
  AccountBalance,
  TrendingUp,
  Gavel,
  LocationOn,
  Chat as ChatIcon,
  Menu as MenuIcon
} from '@mui/icons-material';
import { useRouter } from 'next/router';

export default function Home() {
  const router = useRouter();

  const quickActions = [
    {
      id: 'financial',
      title: 'Asesoría Financiera',
      icon: <AccountBalance sx={{ fontSize: 48 }} />,
      color: '#4A90E2',
      description: 'Presupuestos, préstamos, impuestos',
    },
    {
      id: 'market',
      title: 'Análisis de Mercado',
      icon: <TrendingUp sx={{ fontSize: 48 }} />,
      color: '#50C878',
      description: 'Precios, competencia, demanda',
    },
    {
      id: 'regulatory',
      title: 'Asesoría Legal',
      icon: <Gavel sx={{ fontSize: 48 }} />,
      color: '#FF6B6B',
      description: 'Formalización, permisos',
    },
    {
      id: 'location',
      title: 'Ubicación',
      icon: <LocationOn sx={{ fontSize: 48 }} />,
      color: '#FFA500',
      description: 'Zonas, ferias, networking',
    },
  ];

  return (
    <>
      <Head>
        <title>Bolivia Emprendedores - Tu Asistente Inteligente</title>
        <meta name="description" content="Sistema de asesoría inteligente para emprendedores bolivianos" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <AppBar position="static" sx={{ bgcolor: '#4A90E2' }}>
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            🇧🇴 Bolivia Emprendedores
          </Typography>
          <Button color="inherit" onClick={() => router.push('/chat')}>
            Chat
          </Button>
          <Button color="inherit" onClick={() => router.push('/profile')}>
            Perfil
          </Button>
          <Button color="inherit" onClick={() => router.push('/communities')}>
            Comunidades
          </Button>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Box sx={{ textAlign: 'center', mb: 6 }}>
          <Typography variant="h2" component="h1" gutterBottom fontWeight="bold">
            ¡Hola Emprendedor! 👋
          </Typography>
          <Typography variant="h5" color="text.secondary">
            Tu asistente inteligente para hacer crecer tu negocio
          </Typography>
        </Box>

        <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
          Acciones Rápidas
        </Typography>

        <Grid container spacing={3} sx={{ mb: 4 }}>
          {quickActions.map((action) => (
            <Grid item xs={12} sm={6} md={3} key={action.id}>
              <Card 
                sx={{ 
                  height: '100%',
                  display: 'flex',
                  flexDirection: 'column',
                  transition: 'transform 0.2s',
                  '&:hover': {
                    transform: 'scale(1.05)',
                    boxShadow: 6,
                  }
                }}
              >
                <CardContent sx={{ flexGrow: 1, textAlign: 'center' }}>
                  <Box 
                    sx={{ 
                      color: action.color, 
                      mb: 2,
                      display: 'flex',
                      justifyContent: 'center'
                    }}
                  >
                    {action.icon}
                  </Box>
                  <Typography variant="h6" component="h2" gutterBottom fontWeight="bold">
                    {action.title}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {action.description}
                  </Typography>
                </CardContent>
                <CardActions>
                  <Button 
                    fullWidth 
                    variant="contained" 
                    sx={{ bgcolor: action.color }}
                    onClick={() => router.push(`/chat?agent=${action.id}`)}
                  >
                    Consultar
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>

        <Box sx={{ textAlign: 'center' }}>
          <Button
            variant="contained"
            size="large"
            startIcon={<ChatIcon />}
            sx={{ 
              bgcolor: '#4A90E2',
              py: 2,
              px: 6,
              fontSize: '1.2rem'
            }}
            onClick={() => router.push('/chat')}
          >
            Iniciar Conversación
          </Button>
        </Box>
      </Container>
    </>
  );
}



