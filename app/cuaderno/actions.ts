"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export type ObservationState = { error: string | null };

export async function createObservation(
  _prev: ObservationState,
  formData: FormData
): Promise<ObservationState> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };

  const title = String(formData.get("title") || "").trim();
  const description = String(formData.get("description") || "").trim();
  const category = String(formData.get("category") || "general");
  const lat = parseFloat(String(formData.get("lat") || ""));
  const lng = parseFloat(String(formData.get("lng") || ""));

  if (!title) return { error: "El titulo es obligatorio." };
  if (Number.isNaN(lat) || Number.isNaN(lng))
    return { error: "Debes seleccionar la ubicacion en el mapa." };

  let photoUrl: string | null = null;
  const photo = formData.get("photo") as File | null;
  if (photo && photo.size > 0) {
    const ext = photo.name.split(".").pop() || "jpg";
    const path = `${user.id}/${Date.now()}.${ext}`;
    const { error: upErr } = await supabase.storage
      .from("observations")
      .upload(path, photo, { cacheControl: "3600", upsert: false });
    if (upErr) return { error: `Error subiendo foto: ${upErr.message}` };
    const { data: { publicUrl } } = supabase.storage
      .from("observations")
      .getPublicUrl(path);
    photoUrl = publicUrl;
  }

  const { error } = await supabase.from("observations").insert({
    user_id: user.id,
    title,
    description: description || null,
    category,
    lat,
    lng,
    photo_url: photoUrl,
  });

  if (error) return { error: error.message };

  revalidatePath("/cuaderno");
  redirect("/cuaderno");
}

export async function deleteObservation(id: string) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };

  const { error } = await supabase
    .from("observations")
    .delete()
    .eq("id", id)
    .eq("user_id", user.id);

  if (error) return { error: error.message };
  revalidatePath("/cuaderno");
  return { error: null };
}
