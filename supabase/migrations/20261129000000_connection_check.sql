CREATE OR REPLACE FUNCTION public.check_supabase_connection()
RETURNS integer
LANGUAGE sql
STABLE
SECURITY INVOKER
SET search_path = ''
AS $$
  SELECT 1;
$$;

REVOKE ALL ON FUNCTION public.check_supabase_connection() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.check_supabase_connection() TO anon, authenticated;

NOTIFY pgrst, 'reload schema';
