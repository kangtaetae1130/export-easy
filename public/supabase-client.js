/**
 * EXPORT EASY - Supabase Browser Client Module
 * .env의 VITE_SUPABASE_URL 및 VITE_SUPABASE_ANON_KEY를 사용하여
 * 1) 커뮤니티 게시글/댓글, 2) 서류 체크리스트, 3) AI 상담 로그를 연동합니다.
 */

window.ExportEasySupabase = {
  client: null,
  isInitialized: false,

  // 초기화: 서버의 /api/config 에서 공개 키와 URL을 받아와 Supabase 클라이언트 생성
  async init(retryCount = 0) {
    try {
      const res = await fetch('/api/config');
      if (!res.ok) {
        this.updateBadge(false);
        return;
      }
      const config = await res.json();

      const url = config.supabaseUrl;
      const anonKey = config.supabaseAnonKey;
      const backendConnected = !!config.backendConnected;

      // 라이브러리 로딩 대기 재시도 (최대 20회, 약 3초)
      if (!window.supabase && retryCount < 20) {
        if (backendConnected) {
          this.updateBadge(true);
        }
        setTimeout(() => this.init(retryCount + 1), 150);
        return;
      }

      if (url && anonKey && window.supabase) {
        try {
          this.client = window.supabase.createClient(url, anonKey);
          this.isInitialized = true;
          console.log('[Supabase] 클라우드 DB 클라이언트 정상 연결:', url);
          this.updateBadge(true);
          return;
        } catch (clientErr) {
          console.warn('[Supabase] createClient 경고:', clientErr);
        }
      }

      // 프론트엔드 직접 SDK 로드가 지연되더라도 백엔드가 연동되어 있으면 연결 상태로 표시
      if (backendConnected) {
        this.isInitialized = true;
        this.updateBadge(true);
      } else {
        this.updateBadge(false);
      }
    } catch (e) {
      console.warn('[Supabase] 초기화 중 오류 발생 (로컬 모드로 동작):', e);
      this.updateBadge(false);
    }
  },

  updateBadge(isConnected) {
    const badges = document.querySelectorAll('.supabase-status-badge, #supabaseStatusBadge');
    badges.forEach(badge => {
      if (isConnected) {
        badge.innerHTML = '<i class="fa-solid fa-bolt text-emerald-500 mr-1.5 animate-pulse"></i><span>Supabase DB</span>';
        badge.className = 'supabase-status-badge inline-flex items-center px-2.5 py-1 text-xs font-bold rounded-lg transition shadow-sm bg-emerald-100 text-emerald-800 border border-emerald-300';
        badge.title = 'Supabase 클라우드 데이터베이스에 실시간 연동되어 있습니다.';
      } else {
        badge.innerHTML = '<i class="fa-solid fa-database text-slate-500 mr-1.5"></i><span>Local Mode</span>';
        badge.className = 'supabase-status-badge inline-flex items-center px-2.5 py-1 text-xs font-bold rounded-lg transition shadow-sm bg-slate-100 text-slate-600 border border-slate-300';
        badge.title = '로컬 모드로 동작 중입니다.';
      }
    });
  },

  // 1) 사장님 실전 커뮤니티 (community_posts)
  async getPosts() {
    if (!this.client) return null;
    try {
      const { data, error } = await this.client
        .from('community_posts')
        .select('*')
        .order('created_at', { ascending: false });

      if (error) {
        console.warn('[Supabase] 게시글 불러오기 실패 (테이블 미생성 시 SQL 실행 필요):', error.message);
        return null;
      }

      return (data || []).map(row => ({
        id: row.id,
        title: row.title,
        category: row.category,
        badge: row.badge,
        country: row.country,
        author: row.author,
        authorRole: row.author_role,
        keyTip: row.key_tip,
        content: row.content,
        likes: row.likes || 0,
        commentsCount: row.comments_count || 0,
        date: row.created_at ? row.created_at.substring(0, 10) : ''
      }));
    } catch (e) {
      return null;
    }
  },

  async createPost(postData) {
    if (!this.client) return null;
    try {
      const { data, error } = await this.client
        .from('community_posts')
        .insert([{
          title: postData.title,
          category: postData.category || '꿀팁/노하우',
          badge: postData.badge || '실전후기',
          country: postData.country || '전체',
          author: postData.author || '사장님',
          author_role: postData.authorRole || '소상공인 셀러',
          key_tip: postData.keyTip || '',
          content: postData.content || '',
          likes: 1,
          comments_count: 0
        }])
        .select();

      if (error) {
        console.warn('[Supabase] 글 등록 실패:', error.message);
        return null;
      }
      return data && data[0] ? data[0] : null;
    } catch (e) {
      return null;
    }
  },

  async likePost(postId) {
    if (!this.client) return null;
    try {
      // 1. 현재 likes 조회
      const { data: curr, error: err1 } = await this.client
        .from('community_posts')
        .select('likes')
        .eq('id', postId)
        .single();

      if (err1 || !curr) return null;
      const newLikes = (curr.likes || 0) + 1;

      // 2. 업데이트
      const { error: err2 } = await this.client
        .from('community_posts')
        .update({ likes: newLikes })
        .eq('id', postId);

      if (err2) return null;
      return newLikes;
    } catch (e) {
      return null;
    }
  },

  // 2) 필수 서류 체크리스트 (checklist_progress)
  async getChecklist(userId) {
    if (!this.client) return null;
    try {
      const { data, error } = await this.client
        .from('checklist_progress')
        .select('*')
        .eq('user_id', userId);

      if (error) return null;
      const map = {};
      (data || []).forEach(row => {
        map[row.doc_id] = row.is_completed;
      });
      return map;
    } catch (e) {
      return null;
    }
  },

  async saveChecklistItem(userId, docId, isCompleted, docName) {
    if (!this.client) return null;
    try {
      const payload = {
        user_id: userId,
        doc_id: docId,
        doc_name: docName || '',
        is_completed: isCompleted,
        completed_at: isCompleted ? new Date().toISOString() : null,
        updated_at: new Date().toISOString()
      };

      const { data, error } = await this.client
        .from('checklist_progress')
        .upsert(payload, { onConflict: 'user_id,doc_id' });

      if (error) {
        console.warn('[Supabase] 체크리스트 저장 에러:', error.message);
        return null;
      }
      return data;
    } catch (e) {
      return null;
    }
  },

  // 3) AI 수출닥터 상담 기록 (ai_consult_logs)
  async logAiConsult(userId, userPlan, question, answer, remainingChats) {
    if (!this.client) return null;
    try {
      const { data, error } = await this.client
        .from('ai_consult_logs')
        .insert([{
          user_id: userId || '익명_사장님',
          user_plan: userPlan || 'FREE',
          question: question,
          answer: (answer || '').substring(0, 2000),
          remaining_chats: remainingChats
        }]);

      if (error) {
        console.warn('[Supabase] AI 상담 로그 저장 에러:', error.message);
        return null;
      }
      return data;
    } catch (e) {
      return null;
    }
  }
};

// 즉시 및 DOM 로드 시 초기화 트리거
function initExportEasySupabase() {
  if (window.ExportEasySupabase) {
    window.ExportEasySupabase.init();
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initExportEasySupabase);
} else {
  initExportEasySupabase();
}
