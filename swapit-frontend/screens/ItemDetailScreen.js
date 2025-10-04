import React from 'react';
import { View, Text, StyleSheet } from 'react-native';

function ItemDetailScreen({ route }) {
  const { itemId } = route.params;

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Detalle del Artículo</Text>
      <Text>ID del Artículo: {itemId}</Text>
      {/* Aquí se mostrarán los detalles del artículo */}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  title: {
    fontSize: 24,
    marginBottom: 20,
  },
});

export default ItemDetailScreen;


