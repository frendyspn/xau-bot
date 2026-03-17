import React, { useState, useEffect } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, ScrollView, Switch } from 'react-native';
import messaging from '@react-native-firebase/messaging';
import database from '@react-native-firebase/database';

const Dashboard = () => {
  const [settings, setSettings] = useState({
    daily_profit_goal: 20,
    max_open_pos: 3,
    cooldown_minutes: 30,
    use_pulse: false,
    use_asia: false,
    use_trend: false,
    use_sniper: false // Switch untuk strategi baru
  });

  const [reports, setReports] = useState({ pulse: '...', session: '...', sniper: '...' });
  const [activeTrade, setActiveTrade] = useState({ is_open: false, num_layers: 0 });
  const [marketStats, setMarketStats] = useState({ 
    daily_profit: 0, 
    smc_params: { structure: '...', ob_level: 0, label: '...', reasoning: '...', points: {} } 
  });

  useEffect(() => {
    saveTokenToDatabase();
    const onSettingsChange = database().ref('/bot_settings').on('value', snapshot => {
      if (snapshot.exists()) setSettings(snapshot.val());
    });
    const onReportsChange = database().ref('/strategy_reports').on('value', snapshot => {
      if (snapshot.exists()) setReports(snapshot.val());
    });
    const onTradeChange = database().ref('/active_trade').on('value', snapshot => {
      if (snapshot.exists()) setActiveTrade(snapshot.val());
    });
    const onStatsChange = database().ref('/market_stats').on('value', snapshot => {
      if (snapshot.exists()) setMarketStats(snapshot.val());
    });

    return () => {
      database().ref('/bot_settings').off('value', onSettingsChange);
      database().ref('/strategy_reports').off('value', onReportsChange);
      database().ref('/active_trade').off('value', onTradeChange);
      database().ref('/market_stats').off('value', onStatsChange);
    };
  }, []);

  async function saveTokenToDatabase() {
    try {
      await messaging().requestPermission();
      const token = await messaging().getToken();
      await database().ref('/user_token').set(token);
    } catch (e) { console.log(e); }
  }

  const updateSetting = (key, value) => {
    database().ref('/bot_settings').update({ [key]: value });
  };

  const adjustSetting = (key, currentVal, step) => {
    const newValue = currentVal + step;
    if (newValue >= 0) updateSetting(key, newValue);
  };

  const requestClosePosition = (ticket) => {
    database().ref('/bot_commands').set({
      command: 'CLOSE_SPECIFIC', ticket: ticket, timestamp: database.ServerValue.TIMESTAMP
    });
  };

  const ConfigItem = ({ label, value, onMinus, onPlus }) => (
    <View style={styles.configRow}>
      <Text style={styles.configLabel}>{label}</Text>
      <View style={styles.counterGroup}>
        <TouchableOpacity onPress={onMinus} style={styles.btnCounter}><Text style={styles.btnText}>-</Text></TouchableOpacity>
        <Text style={styles.configValue}>{value}</Text>
        <TouchableOpacity onPress={onPlus} style={styles.btnCounter}><Text style={styles.btnText}>+</Text></TouchableOpacity>
      </View>
    </View>
  );

  return (
    <ScrollView style={styles.container}>
      {/* 1. HEADER PERFORMANCE */}
      <View style={styles.headerCard}>
        <View style={styles.rowBetween}>
            <View>
                <Text style={styles.tinyLabel}>DAILY PROFIT</Text>
                <Text style={styles.profitText}>
                    ${marketStats.daily_profit || 0} <Text style={{fontSize:14, color:'#444'}}>/ ${settings.daily_profit_goal}</Text>
                </Text>
            </View>
            <View style={{alignItems: 'flex-end'}}>
                <Text style={styles.tinyLabel}>ACTIVE LAYERS</Text>
                <Text style={[styles.profitText, {color: activeTrade.num_layers > 0 ? '#00FF00' : '#444'}]}>
                    {activeTrade.num_layers || 0} <Text style={{fontSize:14, color:'#444'}}>/ {settings.max_open_pos}</Text>
                </Text>
            </View>
        </View>
      </View>

      {/* 2. ACTIVE POSITION (Floating Alert) */}
      {activeTrade.is_open && (
        <View style={[styles.activeCard, { borderLeftColor: activeTrade.profit >= 0 ? '#00FF00' : '#FF0000' }]}>
          <View style={styles.rowBetween}>
            <Text style={styles.activeTitle}>🏃 RUNNING POSITION (LATEST)</Text>
            <Text style={[styles.profitLarge, { color: activeTrade.profit >= 0 ? '#00FF00' : '#FF0000' }]}>${activeTrade.profit}</Text>
          </View>
          <View style={styles.tradeGrid}>
            <View><Text style={styles.tinyLabel}>TYPE</Text><Text style={styles.whiteBold}>{activeTrade.type} {activeTrade.volume}</Text></View>
            <View><Text style={styles.tinyLabel}>ENTRY</Text><Text style={styles.whiteBold}>{activeTrade.entry_price}</Text></View>
            <View><Text style={styles.tinyLabel}>SL (SYNC)</Text><Text style={[styles.whiteBold, {color: '#FF4500'}]}>{activeTrade.sl}</Text></View>
          </View>
          <TouchableOpacity style={styles.btnClose} onPress={() => requestClosePosition(activeTrade.ticket)}>
            <Text style={styles.btnTextClose}>🔒 EMERGENCY CLOSE ALL</Text>
          </TouchableOpacity>
        </View>
      )}

      <Text style={styles.sectionTitle}>MARKET STRUCTURE & SMC INSIGHTS</Text>

      {/* 3. SMC INSIGHT CARD */}
      <View style={[styles.stratCard, { borderLeftColor: marketStats.smc_params?.decision === 'GOLDEN ENTRY' ? '#00FF00' : '#444' }]}>
        <View style={styles.rowBetween}>
          <Text style={styles.stratTitle}>🏛️ SMART MONEY (SMC)</Text>
          <View style={{backgroundColor: '#222', paddingHorizontal: 8, borderRadius: 5}}>
             <Text style={{color: '#FFD700', fontSize: 10, fontWeight: 'bold'}}>
                {marketStats.smc_params?.decision || 'ANALYZING'}
             </Text>
          </View>
        </View>

        <View style={{ marginBottom: 15 }}>
          <Text style={styles.tinyLabel}>DECISION LOGIC</Text>
          <Text style={{ color: '#fff', fontSize: 14, letterSpacing: 1, fontWeight: 'bold' }}>
            {marketStats.smc_params?.reasoning || 'Checking Parameters...'}
          </Text>
        </View>

        <View style={styles.pivotGrid}>
          {['HH', 'HL', 'LH', 'LL'].map((key) => (
            <View key={key} style={styles.pivotItem}>
              <Text style={styles.pivotLabel}>{key}</Text>
              <Text style={styles.pivotValue}>{marketStats.smc_params?.points?.[key] || '0.0'}</Text>
            </View>
          ))}
        </View>
      </View>

      <Text style={styles.sectionTitle}>EXECUTION STRATEGIES</Text>

      {/* 4. STRUCTURE SNIPER (PYRAMIDING) */}
      <View style={[styles.stratCard, { borderLeftColor: '#A020F0' }]}>
        <View style={styles.rowBetween}>
          <Text style={styles.stratTitle}>🎯 STRUCTURE SNIPER (BOS)</Text>
          <Switch value={settings.use_sniper} onValueChange={(val) => updateSetting('use_sniper', val)} trackColor={{ false: "#333", true: "#A020F0" }} />
        </View>
        <Text style={styles.tinyLabel}>PYRAMIDING STATUS</Text>
        <Text style={[styles.reportValue, {color: reports.sniper?.includes('BOS') ? '#00FF00' : '#888'}]}>{reports.sniper}</Text>
      </View>

      {/* 5. PULSE SNIPER */}
      <View style={[styles.stratCard, { borderLeftColor: '#FFD700' }]}>
        <View style={styles.rowBetween}>
          <Text style={styles.stratTitle}>⚡ PULSE SNIPER</Text>
          <Switch value={settings.use_pulse} onValueChange={(val) => updateSetting('use_pulse', val)} trackColor={{ false: "#333", true: "#FFD700" }} />
        </View>
        <Text style={styles.tinyLabel}>MOMENTUM REPORT</Text>
        <Text style={[styles.reportValue, {color: reports.pulse?.includes('🟢') ? '#00FF00' : '#888'}]}>{reports.pulse}</Text>
      </View>

      {/* 6. SESSION STRATEGIES */}
      <View style={styles.rowBetween}>
        <View style={[styles.stratCard, { borderLeftColor: '#1E90FF', flex: 1, marginRight: 5 }]}>
            <View style={styles.rowBetween}>
                <Text style={styles.stratTitle}>⛩️ ASIA</Text>
                <Switch value={settings.use_asia} onValueChange={(val) => updateSetting('use_asia', val)} trackColor={{ false: "#333", true: "#1E90FF" }} />
            </View>
            <Text style={[styles.reportValue, {fontSize: 10}]}>{reports.session?.includes('ASIA') ? 'ACTIVE' : 'OFF'}</Text>
        </View>
        <View style={[styles.stratCard, { borderLeftColor: '#FF4500', flex: 1, marginLeft: 5 }]}>
            <View style={styles.rowBetween}>
                <Text style={styles.stratTitle}>🌍 TREND</Text>
                <Switch value={settings.use_trend} onValueChange={(val) => updateSetting('use_trend', val)} trackColor={{ false: "#333", true: "#FF4500" }} />
            </View>
            <Text style={[styles.reportValue, {fontSize: 10}]}>{reports.session?.includes('TREND') ? 'ACTIVE' : 'OFF'}</Text>
        </View>
      </View>

      <View style={{marginVertical: 10, borderBottomWidth: 1, borderBottomColor: '#222'}} />

      {/* 7. BOT CONFIGURATION (Bottom View) */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>⚙️ GLOBAL CONFIGURATION</Text>
        <ConfigItem label="Profit Goal ($)" value={settings.daily_profit_goal} onMinus={() => adjustSetting('daily_profit_goal', settings.daily_profit_goal, -5)} onPlus={() => adjustSetting('daily_profit_goal', settings.daily_profit_goal, 5)} />
        <ConfigItem label="Max Pyramid Layers" value={settings.max_open_pos} onMinus={() => adjustSetting('max_open_pos', settings.max_open_pos, -1)} onPlus={() => adjustSetting('max_open_pos', settings.max_open_pos, 1)} />
        <ConfigItem label="Cooldown (Min)" value={settings.cooldown_minutes} onMinus={() => adjustSetting('cooldown_minutes', settings.cooldown_minutes, -5)} onPlus={() => adjustSetting('cooldown_minutes', settings.cooldown_minutes, 5)} />
        <Text style={styles.footerNote}>Last Sync: {marketStats.smc_params?.last_update || '--:--'}</Text>
      </View>

      <View style={{height: 40}} />
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#000', padding: 15 },
  headerCard: { backgroundColor: '#111', padding: 15, borderRadius: 15, marginBottom: 15 },
  card: { backgroundColor: '#0A0A0A', padding: 15, borderRadius: 15, marginBottom: 12, borderWidth: 1, borderColor: '#111' },
  cardTitle: { color: '#555', fontSize: 10, fontWeight: 'bold', marginBottom: 15, letterSpacing: 1 },
  
  configRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 },
  configLabel: { color: '#888', fontSize: 13 },
  counterGroup: { flexDirection: 'row', alignItems: 'center', gap: 15 },
  btnCounter: { backgroundColor: '#1A1A1A', width: 30, height: 30, borderRadius: 5, alignItems: 'center', justifyContent: 'center' },
  btnText: { color: '#FFD700', fontSize: 18 },
  configValue: { color: '#fff', fontSize: 16, fontWeight: 'bold', width: 30, textAlign: 'center' },

  activeCard: { backgroundColor: '#1A1A1A', padding: 16, borderRadius: 15, marginBottom: 20, borderLeftWidth: 5 },
  activeTitle: { color: '#666', fontSize: 9, fontWeight: 'bold' },
  profitLarge: { fontSize: 26, fontWeight: 'bold' },
  tradeGrid: { flexDirection: 'row', justifyContent: 'space-between', marginTop: 15 },
  
  sectionTitle: { color: '#444', fontSize: 10, fontWeight: 'bold', marginBottom: 12, marginTop: 5 },
  stratCard: { backgroundColor: '#111', padding: 16, borderRadius: 15, marginBottom: 10, borderLeftWidth: 4 },
  stratTitle: { color: '#fff', fontSize: 12, fontWeight: 'bold', opacity: 0.9 },
  
  rowBetween: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  smcMainText: { color: '#FFD700', fontSize: 18, fontWeight: 'bold' },
  
  tinyLabel: { color: '#444', fontSize: 8, fontWeight: 'bold', marginBottom: 4, textTransform: 'uppercase' },
  whiteBold: { color: '#fff', fontSize: 13, fontWeight: 'bold' },
  reportValue: { fontSize: 12, fontWeight: '500' },
  profitText: { color: '#fff', fontSize: 22, fontWeight: 'bold' },
  footerNote: { color: '#333', fontSize: 9, textAlign: 'center', marginTop: 10 },

  btnClose: { backgroundColor: '#FF000015', padding: 10, borderRadius: 8, marginTop: 15, alignItems: 'center', borderWidth: 1, borderColor: '#FF000044' },
  btnTextClose: { color: '#FF0000', fontWeight: 'bold', fontSize: 10 },

  pivotGrid: { flexDirection: 'row', justifyContent: 'space-between', marginTop: 15, paddingTop: 10, borderTopWidth: 1, borderTopColor: '#222' },
  pivotItem: { alignItems: 'center' },
  pivotLabel: { color: '#555', fontSize: 9, fontWeight: 'bold' },
  pivotValue: { color: '#ccc', fontSize: 11, fontWeight: '500', marginTop: 2 },
});

export default Dashboard;