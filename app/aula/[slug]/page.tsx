import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { ArrowLeft, CheckCircle2, Clock, BookOpen, PlayCircle } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";

export default async function CoursePage({
  params,
}: {
  params: { slug: string };
}) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: course }] = await Promise.all([
    supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single(),
    supabase.from("courses").select("*").eq("slug", params.slug).single(),
  ]);

  if (!course) notFound();

  const { data: lessons } = await supabase
    .from("lessons")
    .select("id, slug, title, order_index, duration_minutes")
    .eq("course_id", course.id)
    .order("order_index");

  const { data: progress } = await supabase
    .from("lesson_progress")
    .select("lesson_id")
    .eq("user_id", user.id)
    .in("lesson_id", (lessons || []).map((l) => l.id));

  const completedIds = new Set((progress || []).map((p) => p.lesson_id));
  const completed = (lessons || []).filter((l) => completedIds.has(l.id)).length;
  const total = lessons?.length || 0;
  const pct = total > 0 ? Math.round((completed / total) * 100) : 0;

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar 
        user={user ? { 
          email: user.email!, 
          fullName: profile?.full_name, 
          region: profile?.region, 
          role: profile?.role, 
          avatarUrl: profile?.avatar_url 
        } : null} 
      />

      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link
          href="/aula"
          className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6 transition"
        >
          <ArrowLeft className="w-4 h-4" /> Volver al Aula
        </Link>

        <div className="bg-white rounded-2xl p-6 sm:p-8 border border-mist-200 shadow-sm">
          <span className="inline-block text-[10px] font-semibold uppercase tracking-wider px-2.5 py-1 rounded-full bg-paramo-100 text-paramo-700">
            {course.level}
          </span>
          <h1 className="mt-3 text-3xl sm:text-4xl font-bold text-paramo-900 text-balance">
            {course.title}
          </h1>
          <p className="mt-3 text-mist-600 leading-relaxed max-w-3xl">
            {course.description}
          </p>

          <div className="mt-6 flex items-center gap-5 text-sm text-mist-600 flex-wrap">
            <span className="flex items-center gap-1.5">
              <BookOpen className="w-4 h-4" /> {total} lecciones
            </span>
            <span className="flex items-center gap-1.5">
              <Clock className="w-4 h-4" /> {course.duration_minutes} min
            </span>
            <span className="flex items-center gap-1.5 font-semibold text-paramo-700">
              {completed}/{total} completadas - {pct}%
            </span>
          </div>

          <div className="mt-4 h-2 bg-mist-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-paramo-600 rounded-full transition-all duration-700"
              style={{ width: `${pct}%` }}
            />
          </div>
        </div>

        <h2 className="mt-10 mb-4 text-lg font-bold text-paramo-900">
          Lecciones del curso
        </h2>

        <ol className="space-y-3">
          {(lessons || []).map((lesson, i) => {
            const isDone = completedIds.has(lesson.id);
            return (
              <li key={lesson.id}>
                <Link
                  href={`/aula/${course.slug}/lessons/${lesson.slug}`}
                  className="group flex items-center gap-4 p-4 bg-white rounded-xl border border-mist-200 hover:border-paramo-400 hover:shadow-md transition-all"
                >
                  <div className="shrink-0 w-10 h-10 rounded-full flex items-center justify-center bg-mist-100 text-mist-500 group-hover:bg-paramo-100 group-hover:text-paramo-700 transition">
                    {isDone ? (
                      <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                    ) : (
                      <span className="font-bold text-sm">{i + 1}</span>
                    )}
                  </div>

                  <div className="flex-1 min-w-0">
                    <h3 className={`font-semibold truncate ${isDone ? "text-mist-500" : "text-paramo-900"}`}>
                      {lesson.title}
                    </h3>
                    <p className="text-xs text-mist-500 mt-0.5 flex items-center gap-1">
                      <Clock className="w-3 h-3" /> {lesson.duration_minutes} min
                      {isDone && <span className="ml-2 text-emerald-600 font-medium">- Completada</span>}
                    </p>
                  </div>

                  <PlayCircle className="w-6 h-6 text-mist-300 group-hover:text-paramo-600 transition shrink-0" />
                </Link>
              </li>
            );
          })}
        </ol>
      </main>
    </div>
  );
}
