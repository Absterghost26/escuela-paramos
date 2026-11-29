import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Escuela de Monitoreo Comunitario | Monitoreo Comunitario",
  description:
    "Plataforma de formación y monitoreo participativo para la protección de los páramos colombianos.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="es">
      <body className="antialiased">{children}</body>
    </html>
  );
}
