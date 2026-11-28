"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

export async function toggleLesson(lessonId: string, courseSlug: string, complete: boolean) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };

  console.log(`\n--- GUARDANDO PROGRESO ---`);
  console.log(`Leccion ID: ${lessonId}`);
  console.log(`Marcar como completada: ${complete}`);

  if (complete) {
    const { error } = await supabase
      .from("lesson_progress")
      .upsert({ user_id: user.id, lesson_id: lessonId }, { onConflict: "user_id,lesson_id" });
      
    if (error) {
      console.log("❌ ERROR AL GUARDAR:", error.message);
      return { error: error.message };
    }
  } else {
    const { error } = await supabase
      .from("lesson_progress")
      .delete()
      .eq("user_id", user.id)
      .eq("lesson_id", lessonId);
      
    if (error) {
      console.log("❌ ERROR AL BORRAR:", error.message);
      return { error: error.message };
    }
  }

  console.log("✅ PROGRESO GUARDADO EXITOSAMENTE");
  console.log("--------------------------\n");

  revalidatePath(`/aula/${courseSlug}`);
  revalidatePath(`/aula/${courseSlug}/lessons`);
  revalidatePath(`/aula/${courseSlug}/lessons/${lessonId}`);
  revalidatePath("/aula");
  return { error: null };
}
