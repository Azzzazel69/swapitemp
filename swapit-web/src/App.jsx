import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Textarea } from '@/components/ui/textarea.jsx'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select.jsx'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog.jsx'
import { Search, Plus, User, LogIn, LogOut, Eye, MessageCircle, MapPin, Calendar, Phone, Mail, LocateFixed } from 'lucide-react'
import './App.css'

const API_URL = 'https://8000-izo9qmixdnwadkedrj0lt-ce9266d7.manus.computer/api/v1'

function App() {
  const [user, setUser] = useState(null)
  const [items, setItems] = useState([])
  const [filteredItems, setFilteredItems] = useState([])
  const [loading, setLoading] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('all')
  const [currentView, setCurrentView] = useState('home')
  const [selectedItem, setSelectedItem] = useState(null)
  const [loginForm, setLoginForm] = useState({ email: '', password: '' })
  const [registerForm, setRegisterForm] = useState({ email: '', password: '', phone_number: '', location: '' })
  const [newItemForm, setNewItemForm] = useState({ title: '', description: '', category: '', status: 'available' })
  const [userProfile, setUserProfile] = useState(null)
  const [locationSuggestions, setLocationSuggestions] = useState([])
  const [verificationEmail, setVerificationEmail] = useState("")
  const [verificationCode, setVerificationCode] = useState("")
  const [showExchangeModal, setShowExchangeModal] = useState(false)
  const [selectedItemForExchange, setSelectedItemForExchange] = useState(null)
  const [selectedMyItem, setSelectedMyItem] = useState(null)
  const [myItems, setMyItems] = useState([])
  const [exchanges, setExchanges] = useState([])
  const [exchangeProgress, setExchangeProgress] = useState(0)

  const categories = ['Electrónicos', 'Libros', 'Ropa', 'Hogar', 'Deportes', 'Juguetes', 'Otros']

  useEffect(() => {
    fetchItems()
  }, [])

  useEffect(() => {
    filterItems()
  }, [items, searchTerm, selectedCategory])

  useEffect(() => {
    if (user) {
      fetchUserProfile()
      fetchMyItems()
      fetchExchanges()
    }
  }, [user])

  const fetchItems = async () => {
    try {
      setLoading(true)
      const response = await fetch(`${API_URL}/items/`)
      const data = await response.json()
      setItems(data)
    } catch (error) {
      console.error('Error fetching items:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchUserProfile = async () => {
    if (!user?.token) return
    try {
      const response = await fetch(`${API_URL}/users/me`, {
        headers: {
          'Authorization': `Bearer ${user.token}`
        }
      })
      if (response.ok) {
        const profile = await response.json()
        setUserProfile(profile)
      }
    } catch (error) {
      console.error('Error fetching user profile:', error)
    }
  }

  const filterItems = () => {
    let filtered = items
    
    if (searchTerm) {
      filtered = filtered.filter(item => 
        item.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        item.description.toLowerCase().includes(searchTerm.toLowerCase())
      )
    }
    
    if (selectedCategory !== 'all') {
      filtered = filtered.filter(item => item.category === selectedCategory)
    }
    
    setFilteredItems(filtered)
  }

  const handleLogin = async (e) => {
    e.preventDefault()
    try {
      const formData = new URLSearchParams()
      formData.append('username', loginForm.email)
      formData.append('password', loginForm.password)
      
      const response = await fetch(`${API_URL}/login/access-token`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData
      })
      
      if (response.ok) {
        const data = await response.json()
        setUser({ email: loginForm.email, token: data.access_token })
        setLoginForm({ email: '', password: '' })
      } else {
        alert('Error en el login')
      }
    } catch (error) {
      console.error('Login error:', error)
      alert('Error en el login')
    }
  }

  const handleRegister = async (e) => {
    e.preventDefault()
    try {
      const response = await fetch(`${API_URL}/users/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(registerForm)
      })
      if (response.ok) {
        alert("Usuario registrado exitosamente. Por favor, verifica tu número de teléfono.")
        setRegisterForm({ email: '', password: '', phone_number: '', location: '' })
        setCurrentView("verify-phone")
        setVerificationEmail(registerForm.email)
      } else {
        const error = await response.json()
        alert(error.detail || 'Error en el registro')
      }
    } catch (error) {
      console.error('Register error:', error)
      alert('Error en el registro')
    }
  }

  const handleCreateItem = async (e) => {
    e.preventDefault()
    try {
      const response = await fetch(`${API_URL}/items/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${user.token}`
        },
        body: JSON.stringify(newItemForm)
      })
      
      if (response.ok) {
        alert('Artículo creado exitosamente')
        setNewItemForm({ title: '', description: '', category: '', status: 'available' })
        fetchItems()
        setCurrentView('home')
      } else {
        alert('Error al crear el artículo')
      }
    } catch (error) {
      console.error('Create item error:', error)
      alert('Error al crear el artículo')
    }
  }

  const fetchMyItems = async () => {
    if (!user?.token) return
    try {
      const response = await fetch(`${API_URL}/items/`, {
        headers: {
          'Authorization': `Bearer ${user.token}`
        }
      })
      if (response.ok) {
        const allItems = await response.json()
        // Filtrar solo los artículos del usuario actual
        const userItems = allItems.filter(item => item.user_id === user.id)
        setMyItems(userItems)
      }
    } catch (error) {
      console.error('Error fetching my items:', error)
    }
  }

  const fetchExchanges = async () => {
    if (!user?.token) return
    try {
      const [sentResponse, receivedResponse] = await Promise.all([
        fetch(`${API_URL}/exchanges/sent`, {
          headers: { 'Authorization': `Bearer ${user.token}` }
        }),
        fetch(`${API_URL}/exchanges/received`, {
          headers: { 'Authorization': `Bearer ${user.token}` }
        })
      ])
      
      if (sentResponse.ok && receivedResponse.ok) {
        const sent = await sentResponse.json()
        const received = await receivedResponse.json()
        setExchanges([...sent, ...received])
      }
    } catch (error) {
      console.error('Error fetching exchanges:', error)
    }
  }

  const handleStartExchange = (item) => {
    setSelectedItemForExchange(item)
    setShowExchangeModal(true)
  }

  const handleCreateExchange = async () => {
    if (!selectedMyItem || !selectedItemForExchange) {
      alert('Por favor, selecciona un artículo tuyo para intercambiar')
      return
    }

    try {
      setExchangeProgress(0)
      const progressInterval = setInterval(() => {
        setExchangeProgress(prev => {
          if (prev >= 100) {
            clearInterval(progressInterval)
            return 100
          }
          return prev + 10
        })
      }, 100)

      const response = await fetch(`${API_URL}/exchanges/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${user.token}`
        },
        body: JSON.stringify({
          receiver_id: selectedItemForExchange.user_id,
          proposed_item_id: selectedMyItem.id,
          requested_item_id: selectedItemForExchange.id,
          message: `Hola! Me interesa tu ${selectedItemForExchange.title} y te ofrezco mi ${selectedMyItem.title} a cambio.`
        })
      })

      setTimeout(() => {
        clearInterval(progressInterval)
        setExchangeProgress(0)
        
        if (response.ok) {
          alert('¡Propuesta de intercambio enviada! El propietario será notificado.')
          setShowExchangeModal(false)
          setSelectedMyItem(null)
          setSelectedItemForExchange(null)
          fetchExchanges()
        } else {
          response.json().then(error => {
            alert(error.detail || 'Error al enviar la propuesta')
          })
        }
      }, 1500)

    } catch (error) {
      console.error('Exchange error:', error)
      alert('Error al enviar la propuesta')
      setExchangeProgress(0)
    }
  }

  const handleExchangeAction = async (exchangeId, action) => {
    try {
      const response = await fetch(`${API_URL}/exchanges/${exchangeId}/status`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${user.token}`
        },
        body: JSON.stringify({ status: action })
      })

      if (response.ok) {
        alert(`Intercambio ${action === 'accepted' ? 'aceptado' : 'rechazado'} exitosamente`)
        fetchExchanges()
        if (action === 'accepted') {
          alert('¡Intercambio aceptado! Ahora puedes ver la información de contacto del otro usuario.')
        }
      } else {
        alert('Error al procesar la acción')
      }
    } catch (error) {
      console.error('Exchange action error:', error)
      alert('Error al procesar la acción')
    }
  }

  const handleProposeExchange = async (itemId) => {
    // Función legacy - redirigir a la nueva función
    const item = items.find(i => i.id === itemId)
    if (item) {
      handleStartExchange(item)
    }
  }

  const handleVerifyPhone = async (e) => {
    e.preventDefault()
    try {
      const response = await fetch(`${API_URL}/users/verify-phone`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: verificationEmail,
          verification_code: verificationCode,
        }),
      })

      if (response.ok) {
        alert("Número de teléfono verificado exitosamente. Ya puedes iniciar sesión.")
        setVerificationCode("")
        setVerificationEmail("")
        setCurrentView("login")
      } else {
        const error = await response.json()
        alert(error.detail || "Error al verificar el teléfono")
      }
    } catch (error) {
      console.error("Verify phone error:", error)
      alert("Error al verificar el teléfono")
    }
  }

  const handleLogout = () => {
    setUser(null)
    setUserProfile(null)
    setCurrentView("home")
  }

  const fetchLocationSuggestions = async (query) => {
    if (query.length < 3) {
      setLocationSuggestions([])
      return
    }
    try {
      const response = await fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${query}`)
      const data = await response.json()
      setLocationSuggestions(data.map(item => item.display_name))
    } catch (error) {
      console.error('Error fetching location suggestions:', error)
      setLocationSuggestions([])
    }
  }

  const handleLocationChange = (e) => {
    const value = e.target.value
    setRegisterForm({...registerForm, location: value})
    fetchLocationSuggestions(value)
  }

  const handleLocationSelect = (suggestion) => {
    setRegisterForm({...registerForm, location: suggestion})
    setLocationSuggestions([])
  }

  const handleGeolocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        async (position) => {
          const { latitude, longitude } = position.coords
          try {
            const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${latitude}&lon=${longitude}`)
            const data = await response.json()
            if (data.display_name) {
              setRegisterForm({...registerForm, location: data.display_name})
            }
          } catch (error) {
            console.error('Error getting location from coordinates:', error)
            alert('No se pudo obtener la ubicación a partir de las coordenadas.')
          }
        },
        (error) => {
          console.error('Error getting geolocation:', error)
          alert('No se pudo obtener la ubicación actual. Por favor, introduce tu ubicación manualmente.')
        }
      )
    } else {
      alert('Tu navegador no soporta la geolocalización.')
    }
  }

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <CardTitle className="text-2xl font-bold text-indigo-600">Swapit</CardTitle>
            <CardDescription>Intercambia artículos con otros usuarios</CardDescription>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="login" className="w-full">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="login">Iniciar Sesión</TabsTrigger>
                <TabsTrigger value="register">Registrarse</TabsTrigger>
              </TabsList>
              
              <TabsContent value="login">
                <form onSubmit={handleLogin} className="space-y-4">
                  <div>
                    <Label htmlFor="email">Email</Label>
                    <Input
                      id="email"
                      type="email"
                      value={loginForm.email}
                      onChange={(e) => setLoginForm({...loginForm, email: e.target.value})}
                      required
                    />
                  </div>
                  <div>
                    <Label htmlFor="password">Contraseña</Label>
                    <Input
                      id="password"
                      type="password"
                      value={loginForm.password}
                      onChange={(e) => setLoginForm({...loginForm, password: e.target.value})}
                      required
                    />
                  </div>
                  <Button type="submit" className="w-full">
                    <LogIn className="w-4 h-4 mr-2" />
                    Iniciar Sesión
                  </Button>
                </form>
              </TabsContent>
              
              <TabsContent value="register">
                <form onSubmit={handleRegister} className="space-y-4">
                  <div>
                    <Label htmlFor="reg-email">Email</Label>
                    <Input
                      id="reg-email"
                      type="email"
                      value={registerForm.email}
                      onChange={(e) => setRegisterForm({...registerForm, email: e.target.value})}
                      required
                    />
                  </div>
                  <div>
                    <Label htmlFor="reg-password">Contraseña</Label>
                    <Input
                      id="reg-password"
                      type="password"
                      value={registerForm.password}
                      onChange={(e) => setRegisterForm({...registerForm, password: e.target.value})}
                      required
                    />
                  </div>
                  <div>
                    <Label htmlFor="phone">Teléfono</Label>
                    <Input
                      id="phone"
                      type="tel"
                      value={registerForm.phone_number}
                      onChange={(e) => setRegisterForm({...registerForm, phone_number: e.target.value})}
                      required
                    />
                  </div>
                  <div>
                    <Label htmlFor="location">Ubicación</Label>
                    <Input
                      id="location"
                      type="text"
                      value={registerForm.location}
                      onChange={(e) => setRegisterForm({...registerForm, location: e.target.value})}
                      required
                    />
                  </div>
                  <Button type="submit" className="w-full">
                    <User className="w-4 h-4 mr-2" />
                    Registrarse
                  </Button>
                </form>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-8">
              <h1 className="text-2xl font-bold text-indigo-600 cursor-pointer" onClick={() => setCurrentView('home')}>
                Swapit
              </h1>
              <nav className="flex space-x-4">
                <Button 
                  variant={currentView === 'home' ? 'default' : 'ghost'} 
                  onClick={() => setCurrentView('home')}
                >
                  Inicio
                </Button>
                <Button 
                  variant={currentView === 'add-item' ? 'default' : 'ghost'} 
                  onClick={() => setCurrentView('add-item')}
                >
                  <Plus className="w-4 h-4 mr-2" />
                  Añadir Artículo
                </Button>
                <Button 
                  variant={currentView === 'profile' ? 'default' : 'ghost'} 
                  onClick={() => setCurrentView('profile')}
                >
                  <User className="w-4 h-4 mr-2" />
                  Mi Perfil
                </Button>
                <Button 
                  variant={currentView === 'exchanges' ? 'default' : 'ghost'} 
                  onClick={() => setCurrentView('exchanges')}
                >
                  <MessageCircle className="w-4 h-4 mr-2" />
                  Intercambios
                </Button>
              </nav>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">Hola, {user.email}</span>
              <Button variant="outline" onClick={handleLogout}>
                <LogOut className="w-4 h-4 mr-2" />
                Cerrar Sesión
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {currentView === 'home' && (
          <>
            <div className="mb-8">
              <h2 className="text-3xl font-bold text-gray-900 mb-6">Artículos Disponibles</h2>
              
              <div className="flex flex-col md:flex-row gap-4 mb-6">
                <div className="flex-1">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                    <Input
                      placeholder="Buscar artículos..."
                      className="pl-10"
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                    />
                  </div>
                </div>
                <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                  <SelectTrigger className="w-full md:w-48">
                    <SelectValue placeholder="Categoría" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">Todas las categorías</SelectItem>
                    {categories.map(category => (
                      <SelectItem key={category} value={category}>{category}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            {loading ? (
              <div className="text-center py-8">
                <p className="text-gray-600">Cargando artículos...</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {filteredItems.map((item) => (
                  <Card key={item.id} className="hover:shadow-lg transition-shadow">
                    <CardHeader>
                      <div className="flex justify-between items-start">
                        <CardTitle className="text-lg">{item.title}</CardTitle>
                        <Badge variant="secondary">{item.category}</Badge>
                      </div>
                    </CardHeader>
                    <CardContent>
                      <CardDescription className="mb-4">
                        {item.description}
                      </CardDescription>
                      <div className="flex justify-between items-center">
                        <Badge variant={item.status === 'available' ? 'default' : 'destructive'}>
                          {item.status === 'available' ? 'Disponible' : 'No disponible'}
                        </Badge>
                        <Dialog>
                          <DialogTrigger asChild>
                            <Button size="sm" onClick={() => setSelectedItem(item)}>
                              <Eye className="w-4 h-4 mr-2" />
                              Ver Detalles
                            </Button>
                          </DialogTrigger>
                          <DialogContent className="max-w-md">
                            <DialogHeader>
                              <DialogTitle>{item.title}</DialogTitle>
                              <DialogDescription>
                                <Badge variant="secondary" className="mb-2">{item.category}</Badge>
                              </DialogDescription>
                            </DialogHeader>
                            <div className="space-y-4">
                              <p className="text-gray-700">{item.description}</p>
                              <div className="flex items-center space-x-2 text-sm text-gray-500">
                                <Calendar className="w-4 h-4" />
                                <span>Publicado: {new Date(item.created_at).toLocaleDateString()}</span>
                              </div>
                              <div className="flex items-center space-x-2 text-sm text-gray-500">
                                <MapPin className="w-4 h-4" />
                                <span>Ubicación del propietario</span>
                              </div>
                              {item.status === 'available' && (
                                <Button 
                                  className="w-full" 
                                  onClick={() => handleProposeExchange(item.id)}
                                >
                                  <MessageCircle className="w-4 h-4 mr-2" />
                                  Proponer Intercambio
                                </Button>
                              )}
                            </div>
                          </DialogContent>
                        </Dialog>
                      </div>
                    </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </>
          )}

        {currentView === 'add-item' && (
          <Card className="max-w-lg mx-auto">
            <CardHeader>
              <CardTitle className="text-2xl font-bold text-indigo-600">Añadir Nuevo Artículo</CardTitle>
              <CardDescription>Publica un artículo para intercambiar con otros usuarios.</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleCreateItem} className="space-y-4">
                <div>
                  <Label htmlFor="title">Título</Label>
                  <Input
                    id="title"
                    type="text"
                    value={newItemForm.title}
                    onChange={(e) => setNewItemForm({...newItemForm, title: e.target.value})}
                    required
                  />
                </div>
                <div>
                  <Label htmlFor="description">Descripción</Label>
                  <Textarea
                    id="description"
                    value={newItemForm.description}
                    onChange={(e) => setNewItemForm({...newItemForm, description: e.target.value})}
                    required
                  />
                </div>
                <div>
                  <Label htmlFor="category">Categoría</Label>
                  <Select value={newItemForm.category} onValueChange={(value) => setNewItemForm({...newItemForm, category: value})}>
                    <SelectTrigger>
                      <SelectValue placeholder="Selecciona una categoría" />
                    </SelectTrigger>
                    <SelectContent>
                      {categories.map(category => (
                        <SelectItem key={category} value={category}>{category}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <Button type="submit" className="w-full">
                  <Plus className="w-4 h-4 mr-2" />
                  Publicar Artículo
                </Button>
              </form>
            </CardContent>
          </Card>
        )}

        {currentView === 'profile' && userProfile && (
          <Card className="max-w-lg mx-auto">
            <CardHeader>
              <CardTitle className="text-2xl font-bold text-indigo-600">Mi Perfil</CardTitle>
              <CardDescription>Gestiona la información de tu cuenta.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label>Email:</Label>
                <p className="font-medium">{userProfile.email}</p>
              </div>
              <div>
                <Label>Teléfono:</Label>
                <p className="font-medium">{userProfile.phone_number || 'No especificado'}</p>
              </div>
              <div>
                <Label>Ubicación:</Label>
                <p className="font-medium">{userProfile.location || 'No especificado'}</p>
              </div>
              <Button variant="outline" onClick={handleLogout}>
                <LogOut className="w-4 h-4 mr-2" />
                Cerrar Sesión
              </Button>
            </CardContent>
          </Card>
        )}

        {currentView === 'exchanges' && (
          <Card className="max-w-2xl mx-auto">
            <CardHeader>
              <CardTitle className="text-2xl font-bold text-indigo-600">Mis Intercambios</CardTitle>
              <CardDescription>Gestiona tus propuestas de intercambio.</CardDescription>
            </CardHeader>
            <CardContent>
              {exchanges.length === 0 ? (
                <p className="text-gray-600">No tienes intercambios pendientes o completados.</p>
              ) : (
                <div className="space-y-4">
                  {exchanges.map(exchange => (
                    <Card key={exchange.id} className="p-4">
                      <div className="flex justify-between items-center mb-2">
                        <h3 className="font-semibold">Propuesta para: {exchange.requested_item.title}</h3>
                        <Badge variant={exchange.status === 'pending' ? 'default' : exchange.status === 'accepted' ? 'success' : 'destructive'}>
                          {exchange.status}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-700">Ofreces: {exchange.proposed_item.title}</p>
                      <p className="text-sm text-gray-700">De: {exchange.proposer.email}</p>
                      <p className="text-sm text-gray-700">Mensaje: {exchange.message}</p>
                      {exchange.status === 'pending' && exchange.receiver_id === userProfile.id && (
                        <div className="mt-4 flex space-x-2">
                          <Button size="sm" onClick={() => handleExchangeAction(exchange.id, 'accepted')}>Aceptar</Button>
                          <Button size="sm" variant="outline" onClick={() => handleExchangeAction(exchange.id, 'rejected')}>Rechazar</Button>
                        </div>
                      )}
                      {exchange.status === 'accepted' && (
                        <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-md">
                          <p className="text-green-800 font-medium">¡Intercambio aceptado!</p>
                          <p className="text-sm text-green-700">Contacto del otro usuario:</p>
                          <p className="text-sm text-green-700 flex items-center"><Mail className="w-4 h-4 mr-1" /> {exchange.proposer.email}</p>
                          <p className="text-sm text-green-700 flex items-center"><Phone className="w-4 h-4 mr-1" /> {exchange.proposer.phone_number}</p>
                        </div>
                      )}
                    </Card>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        )}
      </main>
    </div>
  )
}

