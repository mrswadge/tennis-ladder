import React, { useState, useEffect } from 'react';
import './App.css';
import { BrowserRouter, Routes, Route, Link, useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from './components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from './components/ui/card';
import { Input } from './components/ui/input';
import { Label } from './components/ui/label';
import { Textarea } from './components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Badge } from './components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './components/ui/table';
import { CalendarIcon, Trophy, Users, Plus, CheckCircle, XCircle, Clock, MapPin, Phone, Mail } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Landing Page
const HomePage = () => {
  const [clubs, setClubs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchClubs();
  }, []);

  const fetchClubs = async () => {
    try {
      const response = await axios.get(`${API}/clubs`);
      setClubs(response.data);
    } catch (error) {
      console.error('Error fetching clubs:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-white to-blue-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-md shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-3">
              <Trophy className="h-8 w-8 text-green-600" />
              <h1 className="text-2xl font-bold bg-gradient-to-r from-green-600 to-blue-600 bg-clip-text text-transparent">
                Tennis Ladder
              </h1>
            </div>
            <div className="flex space-x-4">
              <Link to="/register-club">
                <Button className="bg-green-600 hover:bg-green-700 text-white">
                  Register Club
                </Button>
              </Link>
              <Link to="/register-player">
                <Button variant="outline" className="border-green-600 text-green-600 hover:bg-green-50">
                  Register Player
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-r from-green-600 to-blue-600 text-white py-24">
        <div className="absolute inset-0 bg-black/10"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-5xl font-bold mb-6">
            Manage Your Tennis Ladder
          </h2>
          <p className="text-xl mb-8 max-w-3xl mx-auto opacity-90">
            The complete solution for tennis clubs to manage singles ladders for men, women, and mixed competitions. 
            Track matches, update rankings, and challenge opponents with our advanced rules engine.
          </p>
          <div className="flex justify-center space-x-6 text-sm opacity-80">
            <div className="flex items-center space-x-2">
              <CheckCircle className="h-5 w-5" />
              <span>Automatic Ranking Updates</span>
            </div>
            <div className="flex items-center space-x-2">
              <CheckCircle className="h-5 w-5" />
              <span>Match Challenge System</span>
            </div>
            <div className="flex items-center space-x-2">
              <CheckCircle className="h-5 w-5" />
              <span>Multiple Ladder Types</span>
            </div>
          </div>
        </div>
      </section>

      {/* Tennis Clubs Section */}
      <section className="py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h3 className="text-3xl font-bold text-gray-900 mb-4">Tennis Clubs</h3>
            <p className="text-lg text-gray-600">
              Explore participating tennis clubs and their active ladders
            </p>
          </div>

          {loading ? (
            <div className="flex justify-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600"></div>
            </div>
          ) : (
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
              {clubs.map((club) => (
                <Card key={club.id} className="group hover:shadow-lg transition-shadow duration-300 border-0 shadow-md">
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between mb-4">
                      <h4 className="font-semibold text-lg text-gray-900 group-hover:text-green-600 transition-colors">
                        {club.name}
                      </h4>
                      <Trophy className="h-5 w-5 text-green-600" />
                    </div>
                    
                    <div className="space-y-2 text-sm text-gray-600 mb-4">
                      <div className="flex items-center space-x-2">
                        <MapPin className="h-4 w-4" />
                        <span>{club.address}</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Mail className="h-4 w-4" />
                        <span>{club.contact_email}</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <Phone className="h-4 w-4" />
                        <span>{club.contact_phone}</span>
                      </div>
                    </div>

                    <Link to={`/club/${club.id}`}>
                      <Button className="w-full bg-gradient-to-r from-green-600 to-blue-600 hover:from-green-700 hover:to-blue-700 text-white">
                        View Ladders
                      </Button>
                    </Link>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}

          {!loading && clubs.length === 0 && (
            <div className="text-center py-12">
              <Trophy className="h-16 w-16 mx-auto text-gray-400 mb-4" />
              <p className="text-lg text-gray-600">No tennis clubs registered yet</p>
              <Link to="/register-club" className="mt-4 inline-block">
                <Button className="bg-green-600 hover:bg-green-700 text-white">
                  Register First Club
                </Button>
              </Link>
            </div>
          )}
        </div>
      </section>
    </div>
  );
};

// Club Registration Form
const RegisterClub = () => {
  const [formData, setFormData] = useState({
    name: '',
    address: '',
    contact_email: '',
    contact_phone: ''
  });
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await axios.post(`${API}/clubs`, formData);
      navigate('/');
    } catch (error) {
      console.error('Error creating club:', error);
      alert('Error creating club. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 py-12">
      <div className="max-w-2xl mx-auto px-4">
        <Card className="shadow-xl border-0">
          <CardHeader className="text-center pb-8">
            <CardTitle className="text-3xl font-bold text-gray-900">Register Tennis Club</CardTitle>
            <p className="text-gray-600 mt-2">Create your club and start managing tennis ladders</p>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <Label htmlFor="name">Club Name</Label>
                <Input
                  id="name"
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  required
                  className="mt-1"
                  placeholder="Enter club name"
                />
              </div>

              <div>
                <Label htmlFor="address">Address</Label>
                <Textarea
                  id="address"
                  name="address"
                  value={formData.address}
                  onChange={handleChange}
                  required
                  className="mt-1"
                  placeholder="Enter club address"
                  rows={3}
                />
              </div>

              <div>
                <Label htmlFor="contact_email">Contact Email</Label>
                <Input
                  id="contact_email"
                  name="contact_email"
                  type="email"
                  value={formData.contact_email}
                  onChange={handleChange}
                  required
                  className="mt-1"
                  placeholder="contact@tennisclub.com"
                />
              </div>

              <div>
                <Label htmlFor="contact_phone">Contact Phone</Label>
                <Input
                  id="contact_phone"
                  name="contact_phone"
                  value={formData.contact_phone}
                  onChange={handleChange}
                  required
                  className="mt-1"
                  placeholder="+1 234 567 8900"
                />
              </div>

              <div className="flex space-x-4 pt-6">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => navigate('/')}
                  className="flex-1"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={loading}
                  className="flex-1 bg-green-600 hover:bg-green-700"
                >
                  {loading ? 'Creating...' : 'Register Club'}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

// Player Registration Form
const RegisterPlayer = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    mobile: '',
    gender: ''
  });
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await axios.post(`${API}/players`, formData);
      navigate('/');
    } catch (error) {
      console.error('Error creating player:', error);
      alert('Error creating player. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 py-12">
      <div className="max-w-2xl mx-auto px-4">
        <Card className="shadow-xl border-0">
          <CardHeader className="text-center pb-8">
            <CardTitle className="text-3xl font-bold text-gray-900">Register Player</CardTitle>
            <p className="text-gray-600 mt-2">Join the tennis community and request club membership</p>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <Label htmlFor="name">Full Name</Label>
                <Input
                  id="name"
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  required
                  className="mt-1"
                  placeholder="Enter your full name"
                />
              </div>

              <div>
                <Label htmlFor="email">Email Address</Label>
                <Input
                  id="email"
                  name="email"
                  type="email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                  className="mt-1"
                  placeholder="your@email.com"
                />
              </div>

              <div>
                <Label htmlFor="mobile">Mobile Phone</Label>
                <Input
                  id="mobile"
                  name="mobile"
                  value={formData.mobile}
                  onChange={handleChange}
                  required
                  className="mt-1"
                  placeholder="+1 234 567 8900"
                />
              </div>

              <div>
                <Label htmlFor="gender">Gender</Label>
                <Select name="gender" onValueChange={(value) => setFormData({...formData, gender: value})}>
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select gender" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="M">Male</SelectItem>
                    <SelectItem value="F">Female</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="flex space-x-4 pt-6">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => navigate('/')}
                  className="flex-1"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={loading}
                  className="flex-1 bg-green-600 hover:bg-green-700"
                >
                  {loading ? 'Creating...' : 'Register Player'}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

// Club Dashboard
const ClubDashboard = () => {
  const { clubId } = useParams();
  const [club, setClub] = useState(null);
  const [activeTab, setActiveTab] = useState('mens');
  const [ladder, setLadder] = useState([]);
  const [matches, setMatches] = useState([]);
  const [players, setPlayers] = useState([]);
  const [membershipRequests, setMembershipRequests] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchClubData();
    fetchLadder(activeTab);
    fetchMatches(activeTab);
    fetchPlayers(activeTab);
    fetchMembershipRequests();
  }, [clubId, activeTab]);

  const fetchClubData = async () => {
    try {
      const response = await axios.get(`${API}/clubs/${clubId}`);
      setClub(response.data);
    } catch (error) {
      console.error('Error fetching club:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLadder = async (ladderType) => {
    try {
      const response = await axios.get(`${API}/clubs/${clubId}/ladder/${ladderType}`);
      setLadder(response.data.entries || []);
    } catch (error) {
      console.error('Error fetching ladder:', error);
      setLadder([]);
    }
  };

  const fetchMatches = async (ladderType) => {
    try {
      const response = await axios.get(`${API}/clubs/${clubId}/matches?ladder_type=${ladderType}`);
      setMatches(response.data || []);
    } catch (error) {
      console.error('Error fetching matches:', error);
      setMatches([]);
    }
  };

  const fetchPlayers = async (ladderType) => {
    try {
      const response = await axios.get(`${API}/clubs/${clubId}/players?ladder_type=${ladderType}`);
      setPlayers(response.data || []);
    } catch (error) {
      console.error('Error fetching players:', error);
      setPlayers([]);
    }
  };

  const fetchMembershipRequests = async () => {
    try {
      const response = await axios.get(`${API}/clubs/${clubId}/membership-requests`);
      setMembershipRequests(response.data || []);
    } catch (error) {
      console.error('Error fetching membership requests:', error);
      setMembershipRequests([]);
    }
  };

  const handleMembershipAction = async (membershipId, action) => {
    try {
      await axios.put(`${API}/memberships/${membershipId}/${action}`);
      fetchMembershipRequests();
      fetchPlayers(activeTab);
    } catch (error) {
      console.error(`Error ${action}ing membership:`, error);
    }
  };

  const refreshLadder = async () => {
    try {
      await axios.post(`${API}/clubs/${clubId}/ladder/${activeTab}/refresh`);
      fetchLadder(activeTab);
    } catch (error) {
      console.error('Error refreshing ladder:', error);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600"></div>
      </div>
    );
  }

  if (!club) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-xl text-gray-600">Club not found</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-md shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex justify-between items-center">
            <div>
              <Link to="/" className="text-green-600 hover:text-green-700 mb-2 inline-block">
                ← Back to Home
              </Link>
              <h1 className="text-3xl font-bold text-gray-900">{club.name}</h1>
              <p className="text-gray-600 mt-1">{club.address}</p>
            </div>
            <div className="flex items-center space-x-4">
              <Badge variant="outline" className="text-green-600 border-green-600">
                {membershipRequests.length} Pending Requests
              </Badge>
              <Button onClick={refreshLadder} className="bg-green-600 hover:bg-green-700">
                Refresh Ladders
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-4 mb-8">
            <TabsTrigger value="mens" className="flex items-center space-x-2">
              <Trophy className="h-4 w-4" />
              <span>Men's Ladder</span>
            </TabsTrigger>
            <TabsTrigger value="womens" className="flex items-center space-x-2">
              <Trophy className="h-4 w-4" />
              <span>Women's Ladder</span>
            </TabsTrigger>
            <TabsTrigger value="mixed" className="flex items-center space-x-2">
              <Trophy className="h-4 w-4" />
              <span>Mixed Ladder</span>
            </TabsTrigger>
            <TabsTrigger value="admin" className="flex items-center space-x-2">
              <Users className="h-4 w-4" />
              <span>Manage</span>
            </TabsTrigger>
          </TabsList>

          {/* Ladder Content */}
          {(activeTab === 'mens' || activeTab === 'womens' || activeTab === 'mixed') && (
            <TabsContent value={activeTab}>
              <div className="grid gap-8 md:grid-cols-2">
                {/* Ladder Rankings */}
                <Card className="shadow-lg border-0">
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      Current Ladder
                      <Badge>{ladder.length} Players</Badge>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {ladder.length > 0 ? (
                      <div className="space-y-2">
                        {ladder.slice(0, 10).map((entry) => (
                          <div key={entry.player_id} className="flex items-center justify-between p-3 bg-white rounded-lg border">
                            <div className="flex items-center space-x-3">
                              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                                entry.position === 1 ? 'bg-yellow-100 text-yellow-800' :
                                entry.position === 2 ? 'bg-gray-100 text-gray-800' :
                                entry.position === 3 ? 'bg-orange-100 text-orange-800' :
                                'bg-blue-50 text-blue-800'
                              }`}>
                                {entry.position}
                              </div>
                              <span className="font-medium">{entry.player_name}</span>
                            </div>
                          </div>
                        ))}
                        {ladder.length > 10 && (
                          <p className="text-center text-gray-500 py-2">
                            ... and {ladder.length - 10} more players
                          </p>
                        )}
                      </div>
                    ) : (
                      <div className="text-center py-8 text-gray-500">
                        No players in this ladder yet
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Recent Matches */}
                <Card className="shadow-lg border-0">
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      Recent Matches
                      <Badge>{matches.filter(m => m.status === 'completed').length} Completed</Badge>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {matches.length > 0 ? (
                      <div className="space-y-3">
                        {matches.slice(0, 8).map((match) => (
                          <div key={match.id} className="p-3 bg-white rounded-lg border">
                            <div className="flex items-center justify-between">
                              <div className="text-sm">
                                <span className="font-medium">{match.challenger_name}</span> vs <span className="font-medium">{match.defender_name}</span>
                              </div>
                              <Badge variant={match.status === 'completed' ? 'default' : 'secondary'}>
                                {match.status}
                              </Badge>
                            </div>
                            {match.status === 'completed' && (match.set1 || match.set2 || match.set3) && (
                              <div className="text-xs text-gray-500 mt-1">
                                Score: {[match.set1, match.set2, match.set3].filter(Boolean).join(', ')}
                              </div>
                            )}
                            <div className="text-xs text-gray-400 mt-1">
                              {new Date(match.match_date).toLocaleDateString()}
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="text-center py-8 text-gray-500">
                        No matches recorded yet
                      </div>
                    )}
                  </CardContent>
                </Card>
              </div>
            </TabsContent>
          )}

          {/* Admin Panel */}
          <TabsContent value="admin">
            <div className="space-y-8">
              {/* Membership Requests */}
              <Card className="shadow-lg border-0">
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    Membership Requests
                    <Badge>{membershipRequests.length} Pending</Badge>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {membershipRequests.length > 0 ? (
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Player Name</TableHead>
                          <TableHead>Email</TableHead>
                          <TableHead>Gender</TableHead>
                          <TableHead>Actions</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {membershipRequests.map((request) => (
                          <TableRow key={request.id}>
                            <TableCell className="font-medium">{request.player_data.name}</TableCell>
                            <TableCell>{request.player_data.email}</TableCell>
                            <TableCell>
                              <Badge variant="outline">
                                {request.player_data.gender === 'M' ? 'Male' : 'Female'}
                              </Badge>
                            </TableCell>
                            <TableCell>
                              <div className="flex space-x-2">
                                <Button
                                  size="sm"
                                  className="bg-green-600 hover:bg-green-700"
                                  onClick={() => handleMembershipAction(request.id, 'approve')}
                                >
                                  <CheckCircle className="h-4 w-4 mr-1" />
                                  Approve
                                </Button>
                                <Button
                                  size="sm"
                                  variant="outline"
                                  onClick={() => handleMembershipAction(request.id, 'decline')}
                                >
                                  <XCircle className="h-4 w-4 mr-1" />
                                  Decline
                                </Button>
                              </div>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  ) : (
                    <div className="text-center py-8 text-gray-500">
                      No pending membership requests
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/register-club" element={<RegisterClub />} />
          <Route path="/register-player" element={<RegisterPlayer />} />
          <Route path="/club/:clubId" element={<ClubDashboard />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;