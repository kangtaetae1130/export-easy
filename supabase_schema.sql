-- =========================================================================
-- EXPORT EASY - Supabase Database Schema (완전 무결 재실행 가능 버전)
-- =========================================================================

-- 1. 스키마 권한 기본 부여
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;

-- 2. 테이블 생성 (이미 있으면 통과)
CREATE TABLE IF NOT EXISTS public.community_posts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT '꿀팁/노하우',
    badge TEXT DEFAULT '실전후기',
    country TEXT DEFAULT '전체',
    author TEXT NOT NULL,
    author_role TEXT DEFAULT '소상공인 셀러',
    key_tip TEXT,
    content TEXT NOT NULL,
    likes INTEGER DEFAULT 0,
    comments_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

CREATE TABLE IF NOT EXISTS public.community_comments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    post_id UUID NOT NULL REFERENCES public.community_posts(id) ON DELETE CASCADE,
    author TEXT NOT NULL,
    author_role TEXT DEFAULT '소상공인',
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

CREATE TABLE IF NOT EXISTS public.checklist_progress (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,
    doc_id TEXT NOT NULL,
    doc_name TEXT,
    is_completed BOOLEAN DEFAULT FALSE,
    completed_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    CONSTRAINT unique_user_doc UNIQUE (user_id, doc_id)
);

CREATE TABLE IF NOT EXISTS public.ai_consult_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,
    user_plan TEXT DEFAULT 'FREE',
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    remaining_chats INTEGER DEFAULT 3,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 3. 테이블 및 시퀀스 권한 부여 (필수)
GRANT ALL ON ALL TABLES IN SCHEMA public TO anon, authenticated, service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated, service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO anon, authenticated, service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO anon, authenticated, service_role;

-- 4. RLS 활성화
ALTER TABLE public.community_posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.community_comments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.checklist_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_consult_logs ENABLE ROW LEVEL SECURITY;

-- 5. 기존 정책 안전 삭제 (중복 생성 에러 방지)
DROP POLICY IF EXISTS "Allow anon read community_posts" ON public.community_posts;
DROP POLICY IF EXISTS "Allow anon insert community_posts" ON public.community_posts;
DROP POLICY IF EXISTS "Allow anon update community_posts" ON public.community_posts;
DROP POLICY IF EXISTS "Allow anon delete community_posts" ON public.community_posts;

DROP POLICY IF EXISTS "Allow anon read community_comments" ON public.community_comments;
DROP POLICY IF EXISTS "Allow anon insert community_comments" ON public.community_comments;

DROP POLICY IF EXISTS "Allow anon read checklist_progress" ON public.checklist_progress;
DROP POLICY IF EXISTS "Allow anon insert checklist_progress" ON public.checklist_progress;
DROP POLICY IF EXISTS "Allow anon update checklist_progress" ON public.checklist_progress;

DROP POLICY IF EXISTS "Allow anon read ai_consult_logs" ON public.ai_consult_logs;
DROP POLICY IF EXISTS "Allow anon insert ai_consult_logs" ON public.ai_consult_logs;

-- 6. 새 정책 등록
CREATE POLICY "Allow anon read community_posts" ON public.community_posts FOR SELECT USING (true);
CREATE POLICY "Allow anon insert community_posts" ON public.community_posts FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow anon update community_posts" ON public.community_posts FOR UPDATE USING (true);
CREATE POLICY "Allow anon delete community_posts" ON public.community_posts FOR DELETE USING (true);

CREATE POLICY "Allow anon read community_comments" ON public.community_comments FOR SELECT USING (true);
CREATE POLICY "Allow anon insert community_comments" ON public.community_comments FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow anon read checklist_progress" ON public.checklist_progress FOR SELECT USING (true);
CREATE POLICY "Allow anon insert checklist_progress" ON public.checklist_progress FOR INSERT WITH CHECK (true);
CREATE POLICY "Allow anon update checklist_progress" ON public.checklist_progress FOR UPDATE USING (true);

CREATE POLICY "Allow anon read ai_consult_logs" ON public.ai_consult_logs FOR SELECT USING (true);
CREATE POLICY "Allow anon insert ai_consult_logs" ON public.ai_consult_logs FOR INSERT WITH CHECK (true);
