import { Suspense } from "react";
import { AuthForm } from "@/components/AuthForm";

export const metadata = { title: "Ingresar - Escuela de Monitoreo Comunitario" };

export default function LoginPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-paramo-900">Bienvenido de vuelta</h1>
      <p className="mt-2 mb-8 text-mist-600">
        Ingresa para continuar tu formacion como monitor comunitario.
      </p>
      <Suspense fallback={<div className="h-96" />}>
        <AuthForm mode="login" />
      </Suspense>
    </div>
  );
}
