import Link from "next/link";
import { PersonaForm } from "@/components/PersonaForm";

export default function NewPersonaPage() {
  return (
    <div className="max-w-2xl">
      <header className="mb-6">
        <Link href="/personas" className="text-sm text-slate-500 hover:text-slate-300">
          ← Personas
        </Link>
        <h1 className="mt-2 text-2xl font-semibold text-white">Persona Builder</h1>
        <p className="mt-1 text-sm text-slate-400">
          Define a reusable AI brand persona. You can generate content from it in the Studio.
        </p>
      </header>
      <PersonaForm />
    </div>
  );
}
