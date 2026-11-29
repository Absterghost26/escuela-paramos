import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { CourseCard, type CourseWithProgress } from "@/components/CourseCard";

export const metadata = { title: "Aula Viva - Escuela Comunitaria" };

export default async function AulaPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [
    { data: profile, error: errProfile },
    { data: courses, error: errCourses },
    { data: lessons, error: errLessons },
    { data: progress, error: errProgress }
  ] = await Promise.all([
    supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single(),
    supabase.from("courses").select("*").order("created_at"),
    supabase.from("lessons").select("id, course_id"),
    supabase.from("lesson_progress").select("lesson_id").eq("user_id", user.id),
  ]);

  // ==========================================
  // ESTOS LOGS APARECERÁN EN TU TERMINAL
  // ==========================================
  console.log("\n--- DIAGNOSTICO AULA ---");
  if (errProfile) console.log("Error Perfil:", errProfile.message);
  if (errCourses) console.log("❌ ERROR CURSOS:", errCourses.message);
  if (errLessons) console.log("❌ ERROR LECCIONES:", errLessons.message);
  console.log("✅ Cursos recibidos desde Supabase:", courses?.length || 0);
  console.log("------------------------\n");

  const completedIds = new Set((progress || []).map((p) => p.lesson_id));

  const coursesWithProgress: CourseWithProgress[] = (courses || []).map((c) => {
    const courseLessons = (lessons || []).filter((l) => l.course_id === c.id);
    const completed = courseLessons.filter((l) => completedIds.has(l.id)).length;
    return { ...c, totalLessons: courseLessons.length, completedLessons: completed };
  });

  const totalLessons = coursesWithProgress.reduce((s, c) => s + c.totalLessons, 0);
  const totalDone = coursesWithProgress.reduce((s, c) => s + c.completedLessons, 0);
  const globalPct = totalLessons > 0 ? Math.round((totalDone / totalLessons) * 100) : 0;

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

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-14">
        <div className="grid lg:grid-cols-3 gap-6 mb-10">
          <div className="lg:col-span-2">
            <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900 text-balance">
              Aula Viva
            </h1>
            <p className="mt-2 text-mist-600 max-w-2xl">
              Hola{profile?.full_name ? `, ${profile.full_name.split(" ")[0]}` : ""}. Continua tu formacion como monitor comunitario del paramo.
            </p>
          </div>

          <div className="bg-gradient-to-br from-paramo-700 to-paramo-900 rounded-2xl p-6 text-white shadow-lg shadow-paramo-900/20">
            <p className="text-xs uppercase tracking-wider text-paramo-200">
              Tu progreso global
            </p>
            <div className="mt-2 flex items-end gap-2">
              <span className="text-4xl font-bold">{globalPct}%</span>
              <span className="text-sm text-paramo-200 mb-1.5">
                {totalDone}/{totalLessons} lecciones
              </span>
            </div>
            <div className="mt-4 h-2 bg-white/15 rounded-full overflow-hidden">
              <div
                className="h-full bg-amber-400 rounded-full transition-all duration-700"
                style={{ width: `${globalPct}%` }}
              />
            </div>
            <p className="mt-3 text-xs text-paramo-100/70">
              {globalPct === 100
                ? "Felicitaciones! Completaste todas las rutas."
                : globalPct > 0
                ? "Buen avance! Sigue asi."
                : "Empieza por cualquier curso para arrancar."}
            </p>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
          {coursesWithProgress.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      </main>
    </div>
  );
}
