-- =====================================================================
-- MentorIA - Migração 01: autenticação via Google (Supabase Auth)
--
-- Executar manualmente no SQL Editor do Supabase.
--
-- 1. senha_hash passa a aceitar NULL: alunos que entram pelo Google
--    não possuem senha local.
-- 2. auth_uid guarda o id do usuário no Supabase Auth (auth.users.id),
--    vinculando o login Google ao registro da tabela usuario.
--    É opcional (NULL permitido) para preservar os usuários já existentes.
--
-- O script é idempotente: pode ser executado mais de uma vez.
-- =====================================================================

BEGIN;

ALTER TABLE public.usuario
    ALTER COLUMN senha_hash DROP NOT NULL;

ALTER TABLE public.usuario
    ADD COLUMN IF NOT EXISTS auth_uid UUID;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'uq_usuario_auth_uid'
    ) THEN
        ALTER TABLE public.usuario
            ADD CONSTRAINT uq_usuario_auth_uid UNIQUE (auth_uid);
    END IF;
END $$;

COMMIT;

-- Conferência (opcional):
-- SELECT column_name, data_type, is_nullable
-- FROM information_schema.columns
-- WHERE table_schema = 'public' AND table_name = 'usuario'
-- ORDER BY ordinal_position;
