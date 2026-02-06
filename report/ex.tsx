import React, { useState, useEffect, useRef } from 'react';
import { StyleSheet, Text, View, Image, Vibration, Button, Platform } from 'react-native';
import { io, Socket } from 'socket.io-client';
import { StatusBar } from 'expo-status-bar';

// ⚠️ YOUR IP FROM THE VIDEO
const LAPTOP_IP = '192.168.26.197'; 
const PORT = 5000;
const SERVER_URL = `http://${LAPTOP_IP}:${PORT}`;

export default function HomeScreen() {
  const [status, setStatus] = useState<'SAFE' | 'DANGER'>('SAFE');
  const [alertData, setAlertData] = useState<any>(null);
  const socketRef = useRef<Socket | null>(null);

  // --- 1. SOCKET LISTENER ---
  useEffect(() => {
    console.log(`🔌 Connecting to ${SERVER_URL}...`);
    socketRef.current = io(SERVER_URL, { transports: ['websocket'] });

    socketRef.current.on('connect', () => console.log('✅ Connected via Socket'));
    
    socketRef.current.on('new_alert', (data) => {
      console.log('⚡ Socket Alert:', data);
      triggerAlert(data);
    });

    return () => { socketRef.current?.disconnect(); };
  }, []);

  // --- 2. BACKUP POLLING (The Fix) ---
  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`${SERVER_URL}/api/alerts`);
        const alerts = await response.json();
        
        if (alerts && alerts.length > 0) {
          const latestAlert = alerts[alerts.length - 1];
          const alertTime = new Date(latestAlert.created_at).getTime();
          const now = new Date().getTime();
          
          // Trigger if alert is less than 5 seconds old
          if (now - alertTime < 5000) { 
            console.log('🔄 Polling Found Alert');
            triggerAlert(latestAlert);
          }
        }
      } catch (error) {
        // Silent fail for polling
      }
    }, 1000); // Check every 1 second

    return () => clearInterval(interval);
  }, []);

  const triggerAlert = (data: any) => {
    setStatus((prev) => {
      if (prev !== 'DANGER') {
        Vibration.vibrate([0, 500, 200, 500]);
        setAlertData(data);
        return 'DANGER';
      }
      return prev;
    });
  };

  const handleDismiss = () => {
    setStatus('SAFE');
    setAlertData(null);
  };

  if (status === 'SAFE') {
    return (
      <View style={styles.containerSafe}>
        <StatusBar style="dark" />
        <View style={styles.iconContainer}><Text style={{ fontSize: 80 }}>🛡️</Text></View>
        <Text style={styles.titleSafe}>Status: SAFE</Text>
        <Text style={styles.subtitle}>Monitoring Zone Active</Text>
        <Text style={styles.ipText}>Connected to: {SERVER_URL}</Text>
      </View>
    );
  }

  return (
    <View style={styles.containerDanger}>
      <StatusBar style="light" />
      <Text style={styles.titleDanger}>⚠️ INTRUSION DETECTED ⚠️</Text>
      {alertData && (
        <View style={styles.card}>
          <Image 
            source={{ uri: `${SERVER_URL}/static/${alertData.image_path}` }} 
            style={styles.alertImage}
            resizeMode="cover"
          />
          <View style={styles.infoRow}>
            <Text style={styles.label}>Species:</Text>
            <Text style={styles.value}>{alertData.species?.toUpperCase()}</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.label}>Risk:</Text>
            <Text style={[styles.value, { color: 'red' }]}>{alertData.risk_level}</Text>
          </View>
        </View>
      )}
      <View style={styles.buttonContainer}>
        <Button title="DISMISS ALERT" onPress={handleDismiss} color="#ff4444" />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  containerSafe: { flex: 1, backgroundColor: '#e6ffe6', alignItems: 'center', justifyContent: 'center' },
  containerDanger: { flex: 1, backgroundColor: '#8b0000', alignItems: 'center', justifyContent: 'center', padding: 20 },
  iconContainer: { marginBottom: 20 },
  titleSafe: { fontSize: 32, fontWeight: 'bold', color: 'green' },
  titleDanger: { fontSize: 24, fontWeight: 'bold', color: 'white', marginBottom: 20, textAlign: 'center' },
  subtitle: { fontSize: 18, color: '#555', marginTop: 10 },
  ipText: { marginTop: 50, color: '#999', fontSize: 12 },
  card: { backgroundColor: 'white', borderRadius: 15, width: '100%', padding: 15, alignItems: 'center', elevation: 5 },
  alertImage: { width: '100%', height: 200, borderRadius: 10, marginBottom: 15, backgroundColor: '#ddd' },
  infoRow: { flexDirection: 'row', justifyContent: 'space-between', width: '100%', marginBottom: 8 },
  label: { fontSize: 18, color: '#333' },
  value: { fontSize: 18, fontWeight: 'bold', color: '#333' },
  buttonContainer: { marginTop: 30, width: '100%', borderRadius: 5, overflow: 'hidden' }
});



import React, { useState, useEffect, useRef } from 'react';
import { StyleSheet, Text, View, Image, Vibration, Button, Platform } from 'react-native';
import { io, Socket } from 'socket.io-client';
import { StatusBar } from 'expo-status-bar';
import { Audio } from 'expo-av'; // Import Audio Library

// ⚠️ YOUR LAPTOP IP
const LAPTOP_IP = '192.168.26.197'; 
const PORT = 5000;
const SERVER_URL = `http://${LAPTOP_IP}:${PORT}`;

// Online Alarm Sound (Siren)
const ALARM_SOUND_URL = 'https://www.soundjay.com/mechanical/sounds/smoke-detector-1.mp3';

export default function HomeScreen() {
  const [status, setStatus] = useState<'SAFE' | 'DANGER'>('SAFE');
  const [alertData, setAlertData] = useState<any>(null);
  const [sound, setSound] = useState<Audio.Sound | null>(null);
  const socketRef = useRef<Socket | null>(null);

  // --- PLAY SOUND FUNCTION ---
  async function playAlarm() {
    console.log('🔊 Playing Alarm...');
    try {
      const { sound } = await Audio.Sound.createAsync(
        { uri: ALARM_SOUND_URL },
        { shouldPlay: true }
      );
      setSound(sound);
      await sound.playAsync();
    } catch (error) {
      console.log('❌ Failed to play sound:', error);
    }
  }

  // --- STOP SOUND FUNCTION ---
  async function stopAlarm() {
    if (sound) {
      console.log('🔇 Stopping Alarm');
      await sound.stopAsync();
      await sound.unloadAsync();
      setSound(null);
    }
  }

  useEffect(() => {
    console.log(`🔌 Connecting to ${SERVER_URL}...`);
    socketRef.current = io(SERVER_URL, { transports: ['websocket'] });

    socketRef.current.on('connect', () => console.log('✅ Connected via Socket'));
    
    socketRef.current.on('new_alert', (data) => {
      console.log('⚡ Socket Alert:', data);
      triggerAlert(data);
    });

    return () => { 
      socketRef.current?.disconnect();
      if (sound) sound.unloadAsync();
    };
  }, []);

  // --- BACKUP POLLING ---
  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`${SERVER_URL}/api/alerts`);
        const alerts = await response.json();
        
        if (alerts && alerts.length > 0) {
          const latestAlert = alerts[alerts.length - 1];
          const alertTime = new Date(latestAlert.created_at).getTime();
          const now = new Date().getTime();
          
          if (now - alertTime < 5000) { 
            console.log('🔄 Polling Found Alert');
            triggerAlert(latestAlert);
          }
        }
      } catch (error) {}
    }, 1000); 

    return () => clearInterval(interval);
  }, []);

  const triggerAlert = (data: any) => {
    setStatus((prev) => {
      if (prev !== 'DANGER') {
        // 1. VIBRATE (Android: Vibrate 1s, Wait 1s, Repeat)
        Vibration.vibrate([0, 1000, 1000, 1000], true); 
        
        // 2. PLAY SOUND
        playAlarm();

        setAlertData(data);
        return 'DANGER';
      }
      return prev;
    });
  };

  const handleDismiss = () => {
    setStatus('SAFE');
    setAlertData(null);
    Vibration.cancel(); // Stop Vibration
    stopAlarm(); // Stop Sound
  };

  if (status === 'SAFE') {
    return (
      <View style={styles.containerSafe}>
        <StatusBar style="dark" />
        <View style={styles.iconContainer}><Text style={{ fontSize: 80 }}>🛡️</Text></View>
        <Text style={styles.titleSafe}>Status: SAFE</Text>
        <Text style={styles.subtitle}>Monitoring Zone Active</Text>
        <Text style={styles.ipText}>Connected to: {SERVER_URL}</Text>
      </View>
    );
  }

  // Construct Image URL
  const imageUrl = alertData ? `${SERVER_URL}/static/${alertData.image_path}` : '';
  console.log('🖼️ Loading Image:', imageUrl);

  return (
    <View style={styles.containerDanger}>
      <StatusBar style="light" />
      <Text style={styles.titleDanger}>⚠️ INTRUSION DETECTED ⚠️</Text>
      {alertData && (
        <View style={styles.card}>
          <Image 
            source={{ uri: imageUrl }} 
            style={styles.alertImage}
            resizeMode="cover"
            onError={(e) => console.log('❌ Image Load Error:', e.nativeEvent.error)}
          />
          <View style={styles.infoRow}>
            <Text style={styles.label}>Species:</Text>
            <Text style={styles.value}>{alertData.species?.toUpperCase()}</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.label}>Risk:</Text>
            <Text style={[styles.value, { color: 'red' }]}>{alertData.risk_level}</Text>
          </View>
        </View>
      )}
      <View style={styles.buttonContainer}>
        <Button title="DISMISS ALERT" onPress={handleDismiss} color="#ff4444" />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  containerSafe: { flex: 1, backgroundColor: '#e6ffe6', alignItems: 'center', justifyContent: 'center' },
  containerDanger: { flex: 1, backgroundColor: '#8b0000', alignItems: 'center', justifyContent: 'center', padding: 20 },
  iconContainer: { marginBottom: 20 },
  titleSafe: { fontSize: 32, fontWeight: 'bold', color: 'green' },
  titleDanger: { fontSize: 24, fontWeight: 'bold', color: 'white', marginBottom: 20, textAlign: 'center' },
  subtitle: { fontSize: 18, color: '#555', marginTop: 10 },
  ipText: { marginTop: 50, color: '#999', fontSize: 12 },
  card: { backgroundColor: 'white', borderRadius: 15, width: '100%', padding: 15, alignItems: 'center', elevation: 5 },
  alertImage: { width: '100%', height: 200, borderRadius: 10, marginBottom: 15, backgroundColor: '#ddd' },
  infoRow: { flexDirection: 'row', justifyContent: 'space-between', width: '100%', marginBottom: 8 },
  label: { fontSize: 18, color: '#333' },
  value: { fontSize: 18, fontWeight: 'bold', color: '#333' },
  buttonContainer: { marginTop: 30, width: '100%', borderRadius: 5, overflow: 'hidden' }
});
