import { Navbar } from "@/components/Navbar";
import { Hero } from "@/components/Hero";
import { Pillars } from "@/components/Pillars";
import { HowItWorks } from "@/components/HowItWorks";
import { Footer } from "@/components/Footer";
import { createClient } from "@/lib/supabase/server";

export default async function Home() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();

  return (
    <main className="min-h-screen bg-mist-50">
      <Navbar user={user ? { email: user.email! } : null} />
      <Hero />
      <Pillars />
      <HowItWorks />
      <Footer />
    </main>
  );
}
