import { useState, useEffect } from 'react';
import Head from 'next/head';
import {
  Container,
  Box,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  AppBar,
  Toolbar,
  IconButton,
  Avatar,
  Chip,
  LinearProgress,
} from '@mui/material';
import {
  ArrowBack as ArrowBackIcon,
  Person as PersonIcon,
  TrendingUp as TrendingUpIcon,
  Business as BusinessIcon,
} from '@mui/icons-material';
import { useRouter } from 'next/router';
import { profileAPI } from '../lib/api';

export default function Profile() {
  const router = useRouter();
  const [profile, setProfile] = useState(null);
  const [kpis, setKPIs] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    try {
      const [profileData, kpisData] = await Promise.all([
        profileAPI.getProfile('web_user'),
        profileAPI.getKPIs('web_user').catch(() => null),
      ]);
      setProfile(profileData);
      setKPIs(kpisData);
    } catch (error) {
      console.error('Error cargando perfil:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <LinearProgress sx={{ width: '50%' }} />
      </Box>
    );
  }

  return (
    <>
      <Head>
        <title>Perfil - Bolivia Emprendedores</title>
      </Head>

      <AppBar position="static" sx={{ bgcolor: '#4A90E2' }}>
        <Toolbar>
          <IconButton edge="start" color="inherit" onClick={() => router.push('/')}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Mi Perfil
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Paper sx={{ p: 4, mb: 3, textAlign: 'center' }}>
          <Avatar sx={{ width: 100, height: 100, mx: 'auto', mb: 2, bgcolor: '#4A90E2' }}>
            <PersonIcon sx={{ fontSize: 60 }} />
          </Avatar>
          <Typography variant="h4" gutterBottom>
            {profile?.full_name || 'Usuario'}
          </Typography>
          <Typography variant="body1" color="text.secondary">
            {profile?.city || 'Bolivia'}
          </Typography>
        </Paper>

        <Typography variant="h5" gutterBottom sx={{ mb: 2 }}>
          Estadísticas
        </Typography>
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={4}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h3" color="primary" fontWeight="bold">
                  {profile?.total_queries || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Consultas Realizadas
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={4}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h3" color="primary" fontWeight="bold">
                  {profile?.total_conversations || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Conversaciones
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={4}>
            <Card>
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h3" color="primary" fontWeight="bold">
                  {profile?.communities_joined || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Comunidades
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {kpis && kpis.overall_score && (
          <>
            <Typography variant="h5" gutterBottom sx={{ mb: 2 }}>
              Score General
            </Typography>
            <Paper sx={{ p: 3, mb: 4 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Typography variant="h2" color="primary" fontWeight="bold" sx={{ mr: 2 }}>
                  {kpis.overall_score.total}
                </Typography>
                <Typography variant="h6" color="text.secondary">
                  / 100
                </Typography>
              </Box>
              <LinearProgress 
                variant="determinate" 
                value={kpis.overall_score.percentage} 
                sx={{ height: 10, borderRadius: 5, mb: 2 }}
              />
              <Chip label={kpis.overall_score.level} color="primary" />
            </Paper>
          </>
        )}

        {profile?.enterprises && profile.enterprises.length > 0 && (
          <>
            <Typography variant="h5" gutterBottom sx={{ mb: 2 }}>
              Mis Emprendimientos
            </Typography>
            <Grid container spacing={2}>
              {profile.enterprises.map((enterprise) => (
                <Grid item xs={12} md={6} key={enterprise.id}>
                  <Card>
                    <CardContent>
                      <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                        <BusinessIcon sx={{ mr: 1, color: '#4A90E2' }} />
                        <Typography variant="h6">{enterprise.name}</Typography>
                      </Box>
                      <Typography variant="body2" color="text.secondary">
                        {enterprise.business_type}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {enterprise.city}
                      </Typography>
                      {enterprise.is_formalized && (
                        <Chip label="Formalizado" size="small" color="success" sx={{ mt: 1 }} />
                      )}
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          </>
        )}
      </Container>
    </>
  );
}



