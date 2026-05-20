import { StatusBar } from 'expo-status-bar';
import React, { useState, useEffect } from 'react';
import { StyleSheet, Text, View, ScrollView, TouchableOpacity, SafeAreaView, Modal, Dimensions } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { LineChart } from 'react-native-chart-kit';

const THEME = {
  bg: '#000000',
  card: '#121212',
  text: '#e5e5e5',
  accentBlue: '#58a6ff',
  accentRed: '#f85149',
  accentOrange: '#d29922',
  accentGreen: '#3fb950',
  border: '#1f1f1f'
};

const MetricCard = ({ title, value, subtitle, color, icon }) => (
  <View style={styles.card}>
    <View style={{flexDirection: 'row', justifyContent: 'space-between'}}>
      <Text style={styles.cardTitle}>{title}</Text>
      {icon && <Ionicons name={icon} size={16} color={color || THEME.accentBlue} />}
    </View>
    <Text style={[styles.cardValue, { color: color || THEME.accentBlue }]}>{value}</Text>
    <Text style={styles.cardSubtitle}>{subtitle}</Text>
  </View>
);

export default function App() {
  const [activeTab, setActiveTab] = useState('Dashboard');
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [notifications, setNotifications] = useState([]);

  // Simulate real-time alerts
  useEffect(() => {
    const timer = setTimeout(() => {
      setNotifications([{ id: 1, msg: "New BruteForce activity detected from ATTACKER_005", time: "Just now" }, ...notifications]);
    }, 5000);
    return () => clearTimeout(timer);
  }, []);

  const timelineData = [
    { id: 1, time: "14:22:01", src: "ATTACKER_001", type: "PortScan", phase: "Reconnaissance", severity: "Low", desc: "Aggressive SYN sweep detected across 1000 ports." },
    { id: 2, time: "14:25:12", src: "ATTACKER_003", type: "BruteForce", phase: "Credential Access", severity: "High", desc: "Multiple failed SSH logins using root account." },
    { id: 3, time: "14:29:45", src: "ATTACKER_001", type: "DDoS", phase: "Impact", severity: "Critical", desc: "High volume UDP flood attempting network saturation." },
    { id: 4, time: "14:35:00", src: "ATTACKER_002", type: "BENIGN", phase: "Normal", severity: "None", desc: "Normal HTTPS web traffic." }
  ];

  const TimelineEvent = ({ event }) => {
    let color = THEME.accentGreen;
    let icon = "checkmark-circle";
    if (event.severity === 'Critical') { color = THEME.accentRed; icon = "alert-circle"; }
    else if (event.severity === 'High') { color = THEME.accentOrange; icon = "warning"; }
    else if (event.severity === 'Low') { color = THEME.accentBlue; icon = "information-circle"; }
    
    return (
      <TouchableOpacity style={[styles.eventItem, { borderLeftColor: color }]} onPress={() => setSelectedEvent(event)}>
        <View style={{flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center'}}>
          <View style={{flexDirection: 'row', alignItems: 'center'}}>
            <Ionicons name={icon} size={14} color={color} style={{marginRight: 6}} />
            <Text style={styles.eventTime}>{event.time}</Text>
          </View>
          <Text style={[styles.eventPhase, {color: color}]}>{event.severity}</Text>
        </View>
        <Text style={styles.eventTitle}>{event.type}</Text>
        <Text style={styles.eventDesc}>Actor: {event.src}</Text>
        <Text style={styles.eventPhase}>Phase: {event.phase}</Text>
      </TouchableOpacity>
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      
      {/* Header */}
      <View style={styles.header}>
        <Ionicons name="shield-checkmark" size={28} color={THEME.accentBlue} style={{marginRight: 10}} />
        <Text style={styles.headerTitle}>SOC Console</Text>
      </View>

      {/* Tabs */}
      <View style={styles.tabContainer}>
        {['Dashboard', 'Timeline', 'AI Insights'].map((tab) => (
          <TouchableOpacity 
            key={tab}
            style={[styles.tab, activeTab === tab && styles.activeTab]}
            onPress={() => setActiveTab(tab)}
          >
            <Text style={[styles.tabText, activeTab === tab && styles.activeTabText]}>{tab}</Text>
          </TouchableOpacity>
        ))}
      </View>

      <ScrollView style={styles.content}>
        {/* Push Notifications Feed */}
        {notifications.length > 0 && (
          <View style={styles.notificationBanner}>
            <Ionicons name="notifications" size={18} color={THEME.bg} style={{marginRight: 8}} />
            <Text style={{color: THEME.bg, fontWeight: 'bold'}}>{notifications[0].msg}</Text>
          </View>
        )}

        {activeTab === 'Dashboard' ? (
          <View>
            <Text style={styles.sectionTitle}>Threat Overview</Text>
            <View style={styles.row}>
              <MetricCard title="Total Flows" value="50k" subtitle="Scanned" icon="analytics" />
              <MetricCard title="Attacks" value="342" subtitle="Detected" color={THEME.accentRed} icon="bug" />
            </View>
            <View style={styles.row}>
              <MetricCard title="Active Actors" value="5" subtitle="Tracking" color={THEME.accentOrange} icon="people" />
              <MetricCard title="System Health" value="Stable" subtitle="RF Engine" color={THEME.accentGreen} icon="pulse" />
            </View>
            
            <Text style={[styles.sectionTitle, {marginTop: 20}]}>Live Network Throughput</Text>
            <View style={{alignItems: 'center', backgroundColor: THEME.card, borderRadius: 8, paddingTop: 10, borderWidth: 1, borderColor: THEME.border, marginBottom: 10}}>
              <LineChart
                data={{
                  labels: ["10s", "8s", "6s", "4s", "2s", "Now"],
                  datasets: [
                    { data: [ 120, 150, 110, 290, 450, 310 ] }
                  ]
                }}
                width={Dimensions.get("window").width - 45} // from react-native
                height={200}
                yAxisSuffix="k"
                withInnerLines={false}
                chartConfig={{
                  backgroundColor: THEME.card,
                  backgroundGradientFrom: THEME.card,
                  backgroundGradientTo: THEME.card,
                  decimalPlaces: 0,
                  color: (opacity = 1) => `rgba(88, 166, 255, ${opacity})`,
                  labelColor: (opacity = 1) => `rgba(139, 148, 158, ${opacity})`,
                  style: { borderRadius: 8 },
                  propsForDots: { r: "4", strokeWidth: "2", stroke: THEME.accentBlue }
                }}
                bezier
                style={{ borderRadius: 8 }}
              />
            </View>

            <Text style={[styles.sectionTitle, {marginTop: 10}]}>Recent Alerts</Text>
            <View style={[styles.card, {borderColor: THEME.accentRed, borderWidth: 1}]}>
              <View style={{flexDirection: 'row', alignItems: 'center'}}>
                <Ionicons name="warning" size={18} color={THEME.accentRed} style={{marginRight: 8}} />
                <Text style={{color: THEME.accentRed, fontWeight: 'bold'}}>CRITICAL: DDoS Attack</Text>
              </View>
              <Text style={{color: THEME.text, marginTop: 5}}>High volume traffic detected from ATTACKER_001. Impact phase confirmed.</Text>
            </View>
          </View>
        ) : activeTab === 'Timeline' ? (
          <View>
            <Text style={styles.sectionTitle}>Chronological Feed</Text>
            {timelineData.map(ev => <TimelineEvent key={ev.id} event={ev} />)}
          </View>
        ) : (
          <View>
            <View style={{flexDirection: 'row', alignItems: 'center', marginBottom: 15}}>
              <Ionicons name="hardware-chip" size={20} color="#fff" style={{marginRight: 8}} />
              <Text style={[styles.sectionTitle, {marginBottom: 0}]}>AI Analyst Narrative</Text>
            </View>
            
            <View style={[styles.card, {backgroundColor: '#161b22', padding: 20}]}>
              <Text style={{color: THEME.accentBlue, fontWeight: 'bold', marginBottom: 10}}>Intelligence Summary for ATTACKER_001</Text>
              <Text style={{color: THEME.text, lineHeight: 22}}>
                Entity ATTACKER_001 exhibited suspicious activity beginning at 14:22, characterized primarily by Active Scanning and Network Denial of Service. 
                This behavior maps directly to the Reconnaissance and Impact Kill Chain phases. 
                The presence of Denial of Service activity suggests a deliberate attempt to disrupt network availability.
              </Text>
              <Text style={{color: THEME.accentOrange, fontWeight: 'bold', marginTop: 15}}>Suggested Mitigation:</Text>
              <Text style={{color: THEME.text, marginTop: 5}}>• Deploy rate limiting.</Text>
              <Text style={{color: THEME.text, marginTop: 5}}>• Update firewall rules to block aggressive scanners.</Text>
            </View>
          </View>
        )}
      </ScrollView>

      {/* Attack Details Modal */}
      <Modal visible={!!selectedEvent} animationType="slide" transparent={true}>
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            {selectedEvent && (
              <>
                <Text style={{color: '#fff', fontSize: 20, fontWeight: 'bold'}}>Attack Details</Text>
                <Text style={{color: THEME.accentBlue, marginTop: 10}}>Actor: {selectedEvent.src}</Text>
                <Text style={{color: THEME.text, marginTop: 5}}>Type: {selectedEvent.type}</Text>
                <Text style={{color: THEME.text, marginTop: 5}}>Severity: {selectedEvent.severity}</Text>
                <Text style={{color: '#8b949e', marginTop: 15}}>AI Analysis:</Text>
                <Text style={{color: THEME.text, marginTop: 5, fontStyle: 'italic'}}>{selectedEvent.desc}</Text>
                <TouchableOpacity style={styles.closeButton} onPress={() => setSelectedEvent(null)}>
                  <Text style={{color: '#fff', fontWeight: 'bold'}}>Close</Text>
                </TouchableOpacity>
              </>
            )}
          </View>
        </View>
      </Modal>

    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: THEME.bg },
  header: { padding: 20, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', marginTop: 30, borderBottomWidth: 1, borderColor: THEME.border },
  headerTitle: { color: THEME.text, fontSize: 22, fontWeight: 'bold' },
  tabContainer: { flexDirection: 'row', borderBottomWidth: 1, borderColor: THEME.border, backgroundColor: THEME.bg },
  tab: { flex: 1, paddingVertical: 15, alignItems: 'center' },
  activeTab: { borderBottomWidth: 2, borderBottomColor: THEME.accentBlue },
  tabText: { color: '#8b949e', fontWeight: '600' },
  activeTabText: { color: THEME.accentBlue },
  content: { flex: 1, padding: 15 },
  sectionTitle: { color: '#fff', fontSize: 18, fontWeight: 'bold', marginBottom: 15 },
  row: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 15 },
  card: { flex: 1, backgroundColor: THEME.card, padding: 15, borderRadius: 8, marginHorizontal: 5, borderWidth: 1, borderColor: THEME.border },
  cardTitle: { color: '#8b949e', fontSize: 13, marginBottom: 5 },
  cardValue: { fontSize: 24, fontWeight: 'bold', marginBottom: 5 },
  cardSubtitle: { color: '#8b949e', fontSize: 11 },
  eventItem: { backgroundColor: THEME.card, padding: 15, borderRadius: 8, marginBottom: 10, borderLeftWidth: 4, borderWidth: 1, borderColor: THEME.border },
  eventTime: { color: '#8b949e', fontSize: 12 },
  eventTitle: { color: '#fff', fontSize: 16, fontWeight: 'bold', marginBottom: 2, marginTop: 5 },
  eventDesc: { color: THEME.text, fontSize: 14 },
  eventPhase: { color: '#8b949e', fontSize: 12, marginTop: 5, fontStyle: 'italic' },
  notificationBanner: { flexDirection: 'row', backgroundColor: THEME.accentBlue, padding: 10, borderRadius: 8, marginBottom: 15, alignItems: 'center' },
  modalOverlay: { flex: 1, backgroundColor: 'rgba(0,0,0,0.8)', justifyContent: 'center', padding: 20 },
  modalContent: { backgroundColor: THEME.card, padding: 20, borderRadius: 8, borderWidth: 1, borderColor: THEME.accentBlue },
  closeButton: { backgroundColor: THEME.accentRed, padding: 10, borderRadius: 8, marginTop: 20, alignItems: 'center' }
});
