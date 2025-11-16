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
  IconButton,
  Chip,
  Avatar,
} from '@mui/material';
import {
  ArrowBack as ArrowBackIcon,
  Groups as GroupsIcon,
  Add as AddIcon,
} from '@mui/icons-material';
import { useRouter } from 'next/router';
import { communityAPI } from '../lib/api';

export default function Communities() {
  const router = useRouter();
  const [communities, setCommunities] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCommunities();
  }, []);

  const loadCommunities = async () => {
    try {
      const data = await communityAPI.getCommunities();
      setCommunities(data.communities || []);
    } catch (error) {
      console.error('Error cargando comunidades:', error);
    } finally {
      setLoading(false);
    }
  };

  const joinCommunity = async (communityId) => {
    try {
      await communityAPI.joinCommunity(communityId, 'web_user');
      alert('¡Te has unido a la comunidad!');
      loadCommunities();
    } catch (error) {
      console.error('Error uniéndose a comunidad:', error);
    }
  };

  return (
    <>
      <Head>
        <title>Comunidades - Bolivia Emprendedores</title>
      </Head>

      <AppBar position="static" sx={{ bgcolor: '#4A90E2' }}>
        <Toolbar>
          <IconButton edge="start" color="inherit" onClick={() => router.push('/')}>
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Comunidades
          </Typography>
          <Button color="inherit" startIcon={<AddIcon />}>
            Crear
          </Button>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
          Únete a una Comunidad
        </Typography>

        <Grid container spacing={3}>
          {communities.map((community) => (
            <Grid item xs={12} sm={6} md={4} key={community.id}>
              <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <CardContent sx={{ flexGrow: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Avatar sx={{ bgcolor: '#4A90E2', mr: 2 }}>
                      <GroupsIcon />
                    </Avatar>
                    <Box>
                      <Typography variant="h6" component="h2">
                        {community.name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {community.member_count || 0} miembros
                      </Typography>
                    </Box>
                  </Box>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    {community.description}
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                    {community.tags?.map((tag, idx) => (
                      <Chip key={idx} label={tag} size="small" variant="outlined" />
                    ))}
                  </Box>
                </CardContent>
                <CardActions>
                  <Button
                    fullWidth
                    variant="contained"
                    onClick={() => joinCommunity(community.id)}
                  >
                    Unirse
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>

        {communities.length === 0 && !loading && (
          <Box sx={{ textAlign: 'center', mt: 4 }}>
            <Typography variant="h6" color="text.secondary">
              No hay comunidades disponibles aún
            </Typography>
          </Box>
        )}
      </Container>
    </>
  );
}



