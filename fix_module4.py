import os

FILES = {}

FILES["app/sensores/page.tsx"] = r'''import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { SensorDashboard } from "@/components/SensorDashboard";

export const metadata = { title: "Sensores - Escuela de Paramos" };

export default async function SensoresPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: sensors }] = await Promise.all([
    supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
    supabase.from("sensors").select("*").limit(1).single(),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar
        user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region }}
      />
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-8">
          <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900">Panel de Sensores</h1>
          <p className="mt-2 text-mist-600">
            Lecturas en tiempo real desde las estaciones de monitoreo en campo.
          </p>
        </div>
        
        {sensors ? (
          <SensorDashboard sensor={sensors} />
        ) : (
          <div className="p-10 text-center bg-white rounded-2xl border border-mist-200">
            No hay sensores registrados.
          </div>
        )}
      </main>
    </div>
  );
}
'''

FILES["components/SensorDashboard.tsx"] = r'''"use client";

import { useEffect, useState } from "react";
import { createClient } from "@/lib/supabase/client";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Activity, Droplets, Thermometer, MapPin } from "lucide-react";

type Reading = {
  id: string;
  temperature: number;
  humidity: number;
  ph: number;
  created_at: string;
};

export function SensorDashboard({ sensor }: { sensor: any }) {
  const [readings, setReadings] = useState<Reading[]>([]);
  const [latest, setLatest] = useState<Reading | null>(null);
  const supabase = createClient();

  useEffect(() => {
    // 1. Cargar datos historicos iniciales
    async function loadInitial() {
      const { data } = await supabase
        .from("sensor_readings")
        .select("*")
        .eq("sensor_id", sensor.id)
        .order("created_at", { ascending: false })
        .limit(20);
      
      if (data && data.length > 0) {
        const formatted = data.reverse().map((r) => ({
          ...r,
          time: new Date(r.created_at).toLocaleTimeString("es-CO", { hour: '2-digit', minute: '2-digit', second: '2-digit' })
        }));
        setReadings(formatted);
        setLatest(formatted[formatted.length - 1]);
      }
    }
    loadInitial();

    // 2. Suscribirse a nuevos datos en tiempo real
    const channel = supabase
      .channel("realtime-sensors")
      .on(
        "postgres_changes",
        { event: "INSERT", schema: "public", table: "sensor_readings", filter: `sensor_id=eq.${sensor.id}` },
        (payload) => {
          const newReading = {
            ...payload.new,
            time: new Date(payload.new.created_at).toLocaleTimeString("es-CO", { hour: '2-digit', minute: '2-digit', second: '2-digit' })
          } as any;
          
          setLatest(newReading);
          setReadings((prev) => {
            const updated = [...prev, newReading];
            return updated.slice(-20); // Mantener solo los ultimos 20
          });
        }
      )
      .subscribe();

    return () => {
      supabase.removeChannel(channel);
    };
  }, [sensor.id, supabase]);

  return (
    <div className="space-y-6">
      {/* Encabezado del Sensor */}
      <div className="bg-white rounded-2xl p-6 border border-mist-200 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-paramo-100 flex items-center justify-center">
            <Activity className="w-6 h-6 text-paramo-700" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-paramo-900">{sensor.name}</h2>
            <p className="text-sm text-mist-500 flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5" /> {sensor.location}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 bg-emerald-50 text-emerald-700 rounded-full text-sm font-semibold w-fit">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
          </span>
          EN VIVO
        </div>
      </div>

      {/* Tarjetas de metricas actuales */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white rounded-2xl p-5 border border-mist-200 shadow-sm">
          <div className="flex items-center gap-2 text-blue-600 mb-2">
            <Thermometer className="w-4 h-4" />
            <span className="text-sm font-semibold">Temperatura</span>
          </div>
          <p className="text-3xl font-bold text-paramo-900 tabular-nums">
            {latest?.temperature?.toFixed(1) || "--"} <span className="text-lg text-mist-400">°C</span>
          </p>
        </div>
        <div className="bg-white rounded-2xl p-5 border border-mist-200 shadow-sm">
          <div className="flex items-center gap-2 text-cyan-600 mb-2">
            <Droplets className="w-4 h-4" />
            <span className="text-sm font-semibold">Humedad</span>
          </div>
          <p className="text-3xl font-bold text-paramo-900 tabular-nums">
            {latest?.humidity?.toFixed(0) || "--"} <span className="text-lg text-mist-400">%</span>
          </p>
        </div>
        <div className="bg-white rounded-2xl p-5 border border-mist-200 shadow-sm">
          <div className="flex items-center gap-2 text-emerald-600 mb-2">
            <Activity className="w-4 h-4" />
            <span className="text-sm font-semibold">pH del Agua</span>
          </div>
          <p className="text-3xl font-bold text-paramo-900 tabular-nums">
            {latest?.ph?.toFixed(2) || "--"}
          </p>
        </div>
      </div>

      {/* Grafica de tiempo real */}
      <div className="bg-white rounded-2xl p-6 border border-mist-200 shadow-sm">
        <h3 className="font-bold text-paramo-900 mb-6">Historial de lecturas</h3>
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={readings}>
              <CartesianGrid strokeDasharray="3 3" stroke="#ebeef1" />
              <XAxis dataKey="time" tick={{ fontSize: 12, fill: '#607a90' }} />
              <YAxis yAxisId="left" tick={{ fontSize: 12, fill: '#607a90' }} domain={['auto', 'auto']} />
              <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 12, fill: '#607a90' }} domain={['auto', 'auto']} />
              <Tooltip 
                contentStyle={{ borderRadius: '12px', border: '1px solid #d4dbe2', fontSize: '12px' }}
                labelStyle={{ fontWeight: 'bold', color: '#183d2c' }}
              />
              <Line yAxisId="left" type="monotone" dataKey="temperature" name="Temp (°C)" stroke="#2563eb" strokeWidth={2} dot={false} isAnimationActive={false} />
              <Line yAxisId="right" type="monotone" dataKey="humidity" name="Humedad (%)" stroke="#0891b2" strokeWidth={2} dot={false} isAnimationActive={false} />
              <Line yAxisId="left" type="monotone" dataKey="ph" name="pH" stroke="#059669" strokeWidth={2} dot={false} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
'''

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")

print("\nListo. Modulo 4 creado.")
