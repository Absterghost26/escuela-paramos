const { createClient } = require('@supabase/supabase-js');
const fs = require('fs');

// Leer las variables manualmente para evitar instalar mas librerias
const envFile = fs.readFileSync('.env.local', 'utf8');
const env = Object.fromEntries(envFile.split('\n').filter(Boolean).map(line => line.split('=')));

const supabase = createClient(env.NEXT_PUBLIC_SUPABASE_URL, env.NEXT_PUBLIC_SUPABASE_ANON_KEY);

async function sendReading() {
  // Generar datos aleatorios realistas para un paramo
  const temp = 8 + Math.random() * 4;      // 8°C a 12°C
  const hum = 75 + Math.random() * 20;     // 75% a 95%
  const ph = 6.5 + Math.random() * 1.0;    // 6.5 a 7.5
  
  // Buscar el sensor que creamos en el SQL
  const { data: sensors } = await supabase.from('sensors').select('id').limit(1);
  
  if (sensors && sensors.length > 0) {
    const { error } = await supabase.from('sensor_readings').insert({
      sensor_id: sensors[0].id,
      temperature: temp,
      humidity: hum,
      ph: ph
    });
    
    if (error) console.error('Error insertando:', error.message);
    else console.log(`📡 Lectura enviada: ${temp.toFixed(1)}°C | ${hum.toFixed(0)}% | pH ${ph.toFixed(2)}`);
  }
}

console.log("Iniciando simulador de sensores (Ctrl+C para detener)...");
setInterval(sendReading, 3000); // Envia cada 3 segundos
