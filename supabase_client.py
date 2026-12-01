"""
EXPORT EASY - Supabase Client Module (Python Backend)
.env의 VITE_SUPABASE_URL 및 VITE_SUPABASE_ANON_KEY를 사용하여
커뮤니티, 체크리스트, AI 상담 로그를 Supabase DB와 연동합니다.
"""

import os
from datetime import datetime
from dotenv import load_dotenv

# .env 환경 변수 로드
_env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(_env_path)

SUPABASE_URL = os.getenv("VITE_SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("VITE_SUPABASE_ANON_KEY")

_client = None


def get_supabase():
    """Supabase 클라이언트 싱글톤 인스턴스 반환"""
    global _client
    if _client is not None:
        return _client

    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        print("[Supabase] VITE_SUPABASE_URL 또는 VITE_SUPABASE_ANON_KEY가 설정되지 않았습니다.")
        return None

    try:
        from supabase import create_client
        _client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        return _client
    except Exception as e:
        print(f"[Supabase] 클라이언트 초기화 실패: {e}")
        return None


# -------------------------------------------------------------
# 1) 사장님 실전 커뮤니티 (community_posts & community_comments)
# -------------------------------------------------------------
def fetch_community_posts_from_supabase():
    """Supabase에서 커뮤니티 게시글 최신순 조회"""
    sb = get_supabase()
    if not sb:
        return None
    try:
        res = sb.table("community_posts").select("*").order("created_at", desc=True).execute()
        # 필드명 매핑 (스네이크 케이스 -> 카멜 케이스)
        posts = []
        for row in res.data:
            posts.append({
                "id": str(row.get("id")),
                "title": row.get("title"),
                "category": row.get("category"),
                "badge": row.get("badge"),
                "country": row.get("country"),
                "author": row.get("author"),
                "authorRole": row.get("author_role"),
                "keyTip": row.get("key_tip"),
                "content": row.get("content"),
                "likes": row.get("likes", 0),
                "commentsCount": row.get("comments_count", 0),
                "date": row.get("created_at", "")[:10] if row.get("created_at") else ""
            })
        return posts
    except Exception as e:
        print(f"[Supabase] 커뮤니티 게시글 조회 실패 (테이블 미생성 가능성): {e}")
        return None


def insert_community_post_to_supabase(post_dict):
    """Supabase에 새 커뮤니티 게시글 저장"""
    sb = get_supabase()
    if not sb:
        return None
    try:
        payload = {
            "title": post_dict.get("title"),
            "category": post_dict.get("category", "꿀팁/노하우"),
            "badge": post_dict.get("badge", "실전후기"),
            "country": post_dict.get("country", "전체"),
            "author": post_dict.get("author", "사장님"),
            "author_role": post_dict.get("authorRole", "소상공인 셀러"),
            "key_tip": post_dict.get("keyTip", ""),
            "content": post_dict.get("content", ""),
            "likes": 1,
            "comments_count": 0
        }
        res = sb.table("community_posts").insert(payload).execute()
        if res.data and len(res.data) > 0:
            inserted = res.data[0]
            return {
                "id": str(inserted.get("id")),
                "title": inserted.get("title"),
                "category": inserted.get("category"),
                "badge": inserted.get("badge"),
                "country": inserted.get("country"),
                "author": inserted.get("author"),
                "authorRole": inserted.get("author_role"),
                "keyTip": inserted.get("key_tip"),
                "content": inserted.get("content"),
                "likes": inserted.get("likes", 1),
                "commentsCount": 0,
                "date": datetime.now().strftime("%Y-%m-%d")
            }
        return None
    except Exception as e:
        print(f"[Supabase] 커뮤니티 게시글 저장 실패: {e}")
        return None


def increment_community_post_like_in_supabase(post_id):
    """게시글 도움돼요(좋아요) 수 1 증가"""
    sb = get_supabase()
    if not sb:
        return None
    try:
        # 현재 likes 조회
        curr = sb.table("community_posts").select("likes").eq("id", post_id).execute()
        if curr.data and len(curr.data) > 0:
            curr_likes = curr.data[0].get("likes", 0) or 0
            new_likes = curr_likes + 1
            sb.table("community_posts").update({"likes": new_likes}).eq("id", post_id).execute()
            return new_likes
        return None
    except Exception as e:
        print(f"[Supabase] 좋아요 업데이트 실패: {e}")
        return None


# -------------------------------------------------------------
# 2) 필수 서류 체크리스트 진행 상황 (checklist_progress)
# -------------------------------------------------------------
def get_user_checklist_progress(user_id):
    """사용자의 서류 체크리스트 진행 상황 조회"""
    sb = get_supabase()
    if not sb:
        return None
    try:
        res = sb.table("checklist_progress").select("*").eq("user_id", user_id).execute()
        progress_map = {}
        for row in res.data:
            progress_map[row.get("doc_id")] = row.get("is_completed", False)
        return progress_map
    except Exception as e:
        print(f"[Supabase] 체크리스트 조회 실패: {e}")
        return None


def upsert_user_checklist_item(user_id, doc_id, is_completed, doc_name=""):
    """서류 체크 상태 업서트 (INSERT or UPDATE)"""
    sb = get_supabase()
    if not sb:
        return None
    try:
        payload = {
            "user_id": user_id,
            "doc_id": doc_id,
            "doc_name": doc_name,
            "is_completed": is_completed,
            "completed_at": datetime.now().isoformat() if is_completed else None,
            "updated_at": datetime.now().isoformat()
        }
        res = sb.table("checklist_progress").upsert(payload, on_conflict="user_id,doc_id").execute()
        return res.data
    except Exception as e:
        print(f"[Supabase] 체크리스트 저장 실패: {e}")
        return None


# -------------------------------------------------------------
# 3) AI 수출닥터 상담 기록 (ai_consult_logs)
# -------------------------------------------------------------
def log_ai_consultation_to_supabase(user_id, user_plan, question, answer, remaining_chats):
    """AI 상담 기록 및 질문 횟수 로그 저장"""
    sb = get_supabase()
    if not sb:
        return None
    try:
        payload = {
            "user_id": user_id or "익명_사장님",
            "user_plan": user_plan or "FREE",
            "question": question,
            "answer": answer[:2000], # 최대 2000자
            "remaining_chats": remaining_chats
        }
        res = sb.table("ai_consult_logs").insert(payload).execute()
        return res.data
    except Exception as e:
        print(f"[Supabase] AI 상담 기록 저장 실패: {e}")
        return None
