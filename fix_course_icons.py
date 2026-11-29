import os

FILES = {}

FILES["components/CourseCard.tsx"] = r'''import Link from "next/link";
import {
  BookOpen, Droplets, Bird, Activity, Scale, Clock, ArrowRight, ShieldAlert,
} from "lucide-react";

const ICONS: Record<string, typeof BookOpen> = {
  BookOpen, Droplets, Bird, Activity, Scale, ShieldAlert,
};

const COLORS: Record<string, { bg: string; text: string; ring: string; bar: string; hover: string }> = {
  paramo: { bg: "bg-paramo-100", text: "text-paramo-700", ring: "ring-paramo-200", bar: "bg-paramo-600", hover: "hover:border-paramo-400 hover:shadow-paramo-900/10" },
  cyan: { bg: "bg-cyan-100", text: "text-cyan-700", ring: "ring-cyan-200", bar: "bg-cyan-600", hover: "hover:border-cyan-400 hover:shadow-cyan-900/10" },
  amber: { bg: "bg-amber-100", text: "text-amber-700", ring: "ring-amber-200", bar: "bg-amber-500", hover: "hover:border-amber-400 hover:shadow-amber-900/10" },
  emerald: { bg: "bg-emerald-100", text: "text-emerald-700", ring: "ring-emerald-200", bar: "bg-emerald-600", hover: "hover:border-emerald-400 hover:shadow-emerald-900/10" },
  red: { bg: "bg-red-100", text: "text-red-700", ring: "ring-red-200", bar: "bg-red-600", hover: "hover:border-red-400 hover:shadow-red-900/10" },
};

export type CourseWithProgress = {
  id: string;
  slug: string;
  title: string;
  description: string | null;
  icon: string | null;
  level: string | null;
  duration_minutes: number | null;
  color: string | null;
  totalLessons: number;
  completedLessons: number;
};

export function CourseCard({ course }: { course: CourseWithProgress }) {
  const Icon = ICONS[course.icon || "BookOpen"] || BookOpen;
  const color = COLORS[course.color || "paramo"] || COLORS.paramo;
  const pct = course.totalLessons > 0
    ? Math.round((course.completedLessons / course.totalLessons) * 100)
    : 0;
  const done = pct === 100 && course.totalLessons > 0;

  return (
    <Link
      href={`/aula/${course.slug}`}
      className={`group block bg-white rounded-2xl p-6 border border-mist-200 transition-all duration-300 hover:shadow-xl hover:-translate-y-1 ${color.hover}`}
    >
      <div className="flex items-start justify-between mb-4">
        <div className={`w-12 h-12 rounded-xl ${color.bg} ${color.text} flex items-center justify-center group-hover:scale-105 transition`}>
          <Icon className="w-6 h-6" />
        </div>
        <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-1 rounded-full bg-mist-100 text-mist-600">
          {course.level}
        </span>
      </div>

      <h3 className="text-lg font-bold text-paramo-900 leading-snug text-balance">
        {course.title}
      </h3>
      <p className="mt-2 text-sm text-mist-600 line-clamp-3">
        {course.description}
      </p>

      <div className="mt-5 flex items-center gap-3 text-xs text-mist-500">
        <span className="flex items-center gap-1">
          <BookOpen className="w-3.5 h-3.5" />
          {course.totalLessons} lecciones
        </span>
        <span className="flex items-center gap-1">
          <Clock className="w-3.5 h-3.5" />
          {course.duration_minutes} min
        </span>
      </div>

      <div className="mt-4">
        <div className="flex items-center justify-between text-xs mb-1.5">
          <span className="text-mist-500">
            {course.completedLessons}/{course.totalLessons} completadas
          </span>
          <span className={`font-semibold ${color.text}`}>{pct}%</span>
        </div>
        <div className="h-1.5 bg-mist-100 rounded-full overflow-hidden">
          <div
            className={`h-full ${color.bar} rounded-full transition-all duration-700 ease-out`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>

      <div className={`mt-5 inline-flex items-center gap-1.5 text-sm font-semibold ${color.text} group-hover:gap-2.5 transition-all`}>
        {done ? "Repasar curso" : course.completedLessons > 0 ? "Continuar" : "Empezar"}
        <ArrowRight className="w-4 h-4" />
      </div>
    </Link>
  );
}
'''

for path, content in FILES.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")
