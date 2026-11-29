import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { ArrowLeft, ArrowRight, Clock } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { LessonToggle } from "@/components/LessonToggle";

export default async function LessonPage({
  params,
}: {
  params: { slug: string; lessonSlug: string };
}) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: course }] = await Promise.all([
    supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single(),
    supabase.from("courses").select("id, slug, title").eq("slug", params.slug).single(),
  ]);

  if (!course) notFound();

  const { data: lessons } = await supabase
    .from("lessons")
    .select("id, slug, title, content, order_index, duration_minutes")
    .eq("course_id", course.id)
    .order("order_index");

  const lesson = (lessons || []).find((l) => l.slug === params.lessonSlug);
  if (!lesson) notFound();

  const idx = lessons!.findIndex((l) => l.id === lesson.id);
  const prev = idx > 0 ? lessons![idx - 1] : null;
  const next = idx < lessons!.length - 1 ? lessons![idx + 1] : null;

  const { data: prog } = await supabase
    .from("lesson_progress")
    .select("id")
    .eq("user_id", user.id)
    .eq("lesson_id", lesson.id)
    .maybeSingle();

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

      <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link
          href={`/aula/${course.slug}`}
          className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6 transition"
        >
          <ArrowLeft className="w-4 h-4" /> {course.title}
        </Link>

        <div className="bg-white rounded-2xl p-6 sm:p-10 border border-mist-200 shadow-sm">
          <div className="flex items-center gap-3 text-xs text-mist-500 mb-4">
            <span className="font-semibold uppercase tracking-wider text-paramo-600">
              Leccion {lesson.order_index}
            </span>
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" /> {lesson.duration_minutes} min
            </span>
          </div>

          <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900 text-balance">
            {lesson.title}
          </h1>

          <div
            className="prose prose-paramo mt-8 max-w-none text-mist-700 leading-relaxed prose-headings:text-paramo-900 prose-headings:font-bold prose-h3:mt-6 prose-h3:text-lg prose-p:my-4 prose-ul:my-4 prose-li:my-1 prose-strong:text-paramo-800"
            dangerouslySetInnerHTML={{ __html: lesson.content || "" }}
          />

          <div className="mt-10 pt-6 border-t border-mist-200 flex justify-center">
            <LessonToggle
              lessonId={lesson.id}
              courseSlug={course.slug}
              initialCompleted={!!prog}
            />
          </div>
        </div>

        <div className="mt-6 flex items-center justify-between gap-3">
          {prev ? (
            <Link
              href={`/aula/${course.slug}/lessons/${prev.slug}`}
              className="group flex-1 flex items-center gap-2 p-4 bg-white rounded-xl border border-mist-200 hover:border-paramo-400 transition"
            >
              <ArrowLeft className="w-4 h-4 text-mist-500 group-hover:text-paramo-700 shrink-0" />
              <div className="min-w-0">
                <p className="text-xs text-mist-500">Anterior</p>
                <p className="font-medium text-sm text-paramo-900 truncate">
                  {prev.title}
                </p>
              </div>
            </Link>
          ) : (
            <div className="flex-1" />
          )}

          {next ? (
            <Link
              href={`/aula/${course.slug}/lessons/${next.slug}`}
              className="group flex-1 flex items-center justify-end gap-2 text-right p-4 bg-white rounded-xl border border-mist-200 hover:border-paramo-400 transition"
            >
              <div className="min-w-0">
                <p className="text-xs text-mist-500">Siguiente</p>
                <p className="font-medium text-sm text-paramo-900 truncate">
                  {next.title}
                </p>
              </div>
              <ArrowRight className="w-4 h-4 text-mist-500 group-hover:text-paramo-700 shrink-0" />
            </Link>
          ) : (
            <div className="flex-1" />
          )}
        </div>
      </main>
    </div>
  );
}
