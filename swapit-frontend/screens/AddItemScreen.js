import React, { useState } from 'react';
import { View, Text, TextInput, Button, StyleSheet, Alert } from 'react-native';
import api from '../utils/api';
import { useAuth } from '../hooks/useAuth';
import jwtDecode from 'jwt-decode';

function AddItemScreen({ navigation }) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('');
  const [image_url, setImageUrl] = useState('');
  const { user } = useAuth();

  const handleAddItem = async () => {
    if (!title || !description || !category) {
      Alert.alert('Campos incompletos', 'Por favor, rellena todos los campos obligatorios.');
      return;
    }

    let userId = null;
    if (user && user.token) {
      try {
        const decodedToken = jwtDecode(user.token);
        userId = decodedToken.sub; // Assuming 'sub' in JWT is the user ID
      } catch (e) {
        console.error('Error decoding JWT:', e);
        Alert.alert('Error', 'No se pudo obtener la información del usuario. Inténtalo de nuevo.');
        return;
      }
    } else {
      Alert.alert('Error', 'No hay usuario autenticado. Por favor, inicia sesión.');
      return;
    }

    try {
      const newItem = {
        user_id: userId,
        title,
        description,
        category,
        image_url,
      };
      await api.post('/items/', newItem);
      Alert.alert('Éxito', 'Artículo añadido correctamente.');
      navigation.goBack();
    } catch (error) {
      console.error('Error al añadir artículo:', error);
      Alert.alert('Error', 'No se pudo añadir el artículo. Inténtalo de nuevo.');
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Añadir Nuevo Artículo</Text>
      <TextInput
        style={styles.input}
        placeholder="Título del Artículo"
        value={title}
        onChangeText={setTitle}
      />
      <TextInput
        style={styles.input}
        placeholder="Descripción"
        value={description}
        onChangeText={setDescription}
        multiline
      />
      <TextInput
        style={styles.input}
        placeholder="Categoría"
        value={category}
        onChangeText={setCategory}
      />
      <TextInput
        style={styles.input}
        placeholder="URL de la Imagen (opcional)"
        value={image_url}
        onChangeText={setImageUrl}
      />
      <Button title="Añadir Artículo" onPress={handleAddItem} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 20,
  },
  title: {
    fontSize: 24,
    marginBottom: 20,
    textAlign: 'center',
  },
  input: {
    width: '100%',
    padding: 10,
    borderWidth: 1,
    borderColor: '#ccc',
    borderRadius: 5,
    marginBottom: 10,
  },
});

export default AddItemScreen;


