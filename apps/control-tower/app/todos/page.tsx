import { createClient } from "../../utils/supabase/server";

export default async function SupabaseConnectionPage() {
  if (!process.env.NEXT_PUBLIC_SUPABASE_URL || !process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY) {
    return <p>Configura las variables de Supabase para probar la conexión.</p>;
  }

  const supabase = await createClient();
  const { data, error } = await supabase.rpc("check_supabase_connection");

  if (error || data !== 1) {
    return <p>No se pudo ejecutar SELECT 1 en Supabase.</p>;
  }

  return <p>Supabase conectado. SELECT 1 devolvió {data}.</p>;
}
