import { Suspense } from "react";
import { AuthForm } from "@/components/AuthForm";

export const metadata = { title: "Registro - Escuela de Monitoreo Comunitario" };

export default function RegisterPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-paramo-900">Unete a la escuela</h1>
      <p className="mt-2 mb-8 text-mist-600">
        Crea tu cuenta para aprender, monitorear y proteger el paramo.
      </p>
      <Suspense fallback={<div className="h-96" />}>
        <AuthForm mode="register" />
      </Suspense>
    </div>
  );
}
