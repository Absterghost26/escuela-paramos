"use client";

import { useState, useTransition } from "react";
import { CheckCircle2, Circle, Loader2 } from "lucide-react";
import { toggleLesson } from "@/app/aula/actions";

export function LessonToggle({
  lessonId,
  courseSlug,
  initialCompleted,
}: {
  lessonId: string;
  courseSlug: string;
  initialCompleted: boolean;
}) {
  const [completed, setCompleted] = useState(initialCompleted);
  const [pending, startTransition] = useTransition();

  function handleClick() {
    const next = !completed;
    setCompleted(next);
    startTransition(async () => {
      const res = await toggleLesson(lessonId, courseSlug, next);
      if (res?.error) setCompleted(!next);
    });
  }

  return (
    <button
      onClick={handleClick}
      disabled={pending}
      className={`inline-flex items-center gap-2 px-5 py-3 rounded-xl font-semibold transition-all ${
        completed
          ? "bg-emerald-50 text-emerald-700 border border-emerald-200 hover:bg-emerald-100"
          : "bg-paramo-700 text-white hover:bg-paramo-800 shadow-lg shadow-paramo-700/20 hover:-translate-y-0.5"
      } disabled:opacity-60`}
    >
      {pending ? (
        <Loader2 className="w-5 h-5 animate-spin" />
      ) : completed ? (
        <CheckCircle2 className="w-5 h-5" />
      ) : (
        <Circle className="w-5 h-5" />
      )}
      {completed ? "Completada" : "Marcar como completada"}
    </button>
  );
}
