from django.views.generic import DetailView, ListView
from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse, StreamingHttpResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.utils.text import slugify
from django.views.decorators.csrf import csrf_exempt
import json
import os
import time
import uuid
from dotenv import load_dotenv

from .models import Post, Category, Script, ChatSession, ChatMessage
from .llm_providers import get_available_providers, get_client, get_model_config
from .llm_config import SYSTEM_PROMPT
from .calendar_service import (
    gen_month, day_info, to_lunar, day_ganzhi, year_ganzhi, month_ganzhi,
    gz_year_for_date, jianchu, build_ics, STEMS, BRANCHES,
    SOLAR_HOLIDAYS, find_traditional_holiday,
)
from datetime import date

load_dotenv()


class PostListView(ListView):
    model = Post
    template_name = "blog/post_list.html"
    context_object_name = "posts"

    def get_queryset(self):
        return Post.objects.filter(published=True).order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["scripts"] = Script.objects.all().order_by("-updated_at")[:8]
        return context


class PostDetailView(DetailView):
    model = Post
    template_name = "blog/post_detail.html"
    context_object_name = "post"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        return context


class CategoryDetailView(DetailView):
    model = Category
    template_name = "blog/category_detail.html"
    context_object_name = "category"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["posts"] = self.object.posts.filter(published=True).order_by("-created_at")
        return context


# ==================== 脚本编辑器 ====================

def script_editor(request, slug=None):
    """脚本编辑器页面"""
    script = None
    if slug:
        script = get_object_or_404(Script, slug=slug)
    
    scripts = Script.objects.all().order_by("-updated_at")
    
    context = {
        "script": script,
        "scripts": scripts,
        "categories": Category.objects.all(),
    }
    return render(request, "blog/script_editor.html", context)


@csrf_exempt
@require_http_methods(["POST"])
def save_script(request):
    """保存脚本"""
    try:
        data = json.loads(request.body)
        script_id = data.get("id")
        title = data.get("title", "").strip()
        content = data.get("content", "")
        description = data.get("description", "").strip()

        if not title:
            return JsonResponse({"success": False, "error": "脚本名称不能为空"}, status=400)

        if script_id:
            # 更新现有脚本
            script = get_object_or_404(Script, id=script_id)
            script.title = title
            script.content = content
            script.description = description
        else:
            # 创建新脚本
            script = Script.objects.create(
                title=title,
                content=content,
                description=description
            )
        
        script.save()
        
        return JsonResponse({
            "success": True,
            "script": {
                "id": script.id,
                "slug": script.slug,
                "title": script.title,
                "content": script.content,
                "description": script.description,
                "updated_at": script.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            }
        })
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@require_http_methods(["GET"])
def load_script(request, slug):
    """加载脚本"""
    try:
        script = get_object_or_404(Script, slug=slug)
        return JsonResponse({
            "success": True,
            "script": {
                "id": script.id,
                "slug": script.slug,
                "title": script.title,
                "content": script.content,
                "description": script.description,
                "updated_at": script.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            }
        })
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def delete_script(request):
    """删除脚本"""
    try:
        data = json.loads(request.body)
        script_id = data.get("id")
        
        if not script_id:
            return JsonResponse({"success": False, "error": "脚本ID不能为空"}, status=400)
        
        script = get_object_or_404(Script, id=script_id)
        script.delete()
        
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# ==================== 聊天 Agent (多模型) ====================

# 单页最多渲染/请求的消息条数，超出部分通过“加载更早消息”按需拉取
CHAT_PAGE_MESSAGE_LIMIT = 50
CHAT_HISTORY_MAX_LIMIT = 200
# 送入模型的上下文最大条数（约 30 轮），避免长会话请求体与推理耗时无限增长
CHAT_CONTEXT_MAX_MESSAGES = 60


def _chat_message_payload(message):
    """消息序列化，统一前端字段口径"""
    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "created_at": message.created_at.isoformat(),
    }


def _build_context(session):
    """以数据库中的会话消息作为模型上下文（服务端权威，避免客户端重复上传历史）"""
    history = list(session.messages.order_by("id").values("role", "content"))
    if len(history) > CHAT_CONTEXT_MAX_MESSAGES:
        history = history[-CHAT_CONTEXT_MAX_MESSAGES:]
        # 上下文从用户消息开始，避免出现“助手先说话”的非法序列
        while history and history[0]["role"] != "user":
            history.pop(0)
    return [{"role": "system", "content": SYSTEM_PROMPT}] + history


def chat_page(request, session_id=None):
    """聊天页面骨架（消息随页面一起下发，长会话只取最近一段）"""
    session = None
    initial_messages = []
    initial_has_more = False
    initial_next_cursor = None

    if session_id:
        session = get_object_or_404(ChatSession, session_id=session_id)
        rows = list(session.messages.order_by("-id")[:CHAT_PAGE_MESSAGE_LIMIT])
        rows.reverse()
        initial_messages = [_chat_message_payload(m) for m in rows]
        initial_has_more = session.messages.count() > len(rows)
        if rows:
            initial_next_cursor = rows[0].id

    context = {
        "categories": Category.objects.all(),
        "session": session,
        "initial_messages": initial_messages,
        "initial_has_more": initial_has_more,
        "initial_next_cursor": initial_next_cursor,
    }
    return render(request, "blog/chat.html", context)


@csrf_exempt
@require_http_methods(["POST"])
def chat_api(request):
    """聊天 API - 流式输出 (OpenAI 兼容多模型版本)

    客户端只提交本轮输入，历史上下文由服务端从数据库读取，
    避免每次请求都上传整段对话（长会话下请求体与前端序列化都会明显变慢）。
    """
    try:
        data = json.loads(request.body)
        user_input = (data.get("input") or "").strip()
        provider_key = data.get("provider")
        model = data.get("model")
        session_id = data.get("session_id")

        if not user_input:
            return JsonResponse({"success": False, "error": "输入不能为空"}, status=400)

        if not provider_key:
            return JsonResponse({"success": False, "error": "请指定模型提供商"}, status=400)

        try:
            cfg = get_model_config(provider_key)
            client = get_client(provider_key)
            model_name = model or cfg["default_model"]
        except ValueError as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)

        session = None
        if session_id:
            session = ChatSession.objects.filter(session_id=session_id).first()

        if not session:
            session = ChatSession.objects.create(
                title=user_input[:30] + ("..." if len(user_input) > 30 else ""),
                model_name=f"{provider_key}/{model_name}"
            )
            session_id = session.session_id

        # 用户消息先落库，随后的上下文统一从库里取，保证前后端一致
        ChatMessage.objects.create(session=session, role="user", content=user_input)
        api_messages = _build_context(session)

        def generate():
            chunks = []
            try:
                yield f"data: {{\"session_id\": \"{session_id}\"}}\n\n"
                response = client.chat.completions.create(
                    model=model_name, messages=api_messages, stream=True,
                )
                for chunk in response:
                    choices = getattr(chunk, "choices", None)
                    delta = choices[0].delta if choices else None
                    content = delta.content if delta and delta.content else ""
                    finish_reason = choices[0].finish_reason if choices else None

                    if content:
                        chunks.append(content)

                    chunk_data = {
                        "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
                        "object": "chat.completion.chunk",
                        "created": int(time.time()),
                        "model": model_name,
                        "provider": provider_key,
                        "choices": [{
                            "index": 0,
                            "delta": {"content": content} if content else {},
                            "finish_reason": finish_reason,
                        }],
                    }
                    yield f"data: {json.dumps(chunk_data, ensure_ascii=False)}\n\n"
                    if finish_reason:
                        yield "data: [DONE]\n\n"
                        break

            except Exception as e:
                yield f"data: {{\"error\": {json.dumps(str(e))}}}\n\n"
            finally:
                # 正常结束、报错或客户端中断都保存已生成内容，历史记录才不会缺段
                final_content = "".join(chunks)
                if final_content:
                    ChatMessage.objects.create(session=session, role="assistant", content=final_content)
                    session.title = user_input[:30] + ("..." if len(user_input) > 30 else "")
                    session.save(update_fields=["title", "updated_at"])

        return StreamingHttpResponse(
            generate(),
            content_type='text/event-stream',
            headers={'Cache-Control': 'no-cache'}
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def providers_api(request):
    """获取可用模型提供商列表"""
    providers = get_available_providers()
    if not providers:
        return JsonResponse({"success": True, "providers": {}, "message": "暂无可用模型，请在 .env 中配置 API Key"})
    return JsonResponse({"success": True, "providers": providers})


@csrf_exempt
@require_http_methods(["GET"])
def chat_sessions_api(request):
    """获取聊天会话列表"""
    sessions = ChatSession.objects.all().order_by("-updated_at")[:50]
    return JsonResponse({
        "success": True,
        "sessions": [
            {
                "id": s.session_id,
                "title": s.title,
                "model": s.model_name,
                "created_at": s.created_at.isoformat(),
                "updated_at": s.updated_at.isoformat()
            }
            for s in sessions
        ]
    })


@csrf_exempt
@require_http_methods(["GET"])
def chat_history_api(request, session_id):
    """获取指定会话的历史消息（游标分页，可按需加载更早的消息）"""
    session = get_object_or_404(ChatSession, session_id=session_id)

    try:
        limit = int(request.GET.get("limit", CHAT_PAGE_MESSAGE_LIMIT))
    except (TypeError, ValueError):
        limit = CHAT_PAGE_MESSAGE_LIMIT
    limit = max(1, min(limit, CHAT_HISTORY_MAX_LIMIT))

    queryset = session.messages.all()
    before = request.GET.get("before")
    if before:
        try:
            queryset = queryset.filter(id__lt=int(before))
        except (TypeError, ValueError):
            pass

    rows = list(queryset.order_by("-id")[:limit])
    rows.reverse()

    has_more = False
    if rows:
        has_more = session.messages.filter(id__lt=rows[0].id).exists()

    return JsonResponse({
        "success": True,
        "session": {
            "id": session.session_id,
            "title": session.title,
            "model": session.model_name
        },
        "messages": [_chat_message_payload(m) for m in rows],
        "total": session.messages.count(),
        "has_more": has_more,
        "next_cursor": rows[0].id if rows else None,
    })


@csrf_exempt
@require_http_methods(["POST"])
def chat_delete_session_api(request):
    """删除会话"""
    try:
        data = json.loads(request.body)
        session_id = data.get("session_id")
        if not session_id:
            return JsonResponse({"success": False, "error": "缺少 session_id"}, status=400)
        
        session = get_object_or_404(ChatSession, session_id=session_id)
        session.delete()
        return JsonResponse({"success": True})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# ==================== 万年历 ====================

def calendar_page(request):
    """万年历页面"""
    today = date.today()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))
    if month < 1:
        year, month = year - 1, 12
    if month > 12:
        year, month = year + 1, 1
    rows = gen_month(year, month)
    prev_y, prev_m = (year - 1, 12) if month == 1 else (year, month - 1)
    next_y, next_m = (year + 1, 1) if month == 12 else (year, month + 1)
    context = {
        "categories": Category.objects.all(),
        "year": year, "month": month, "rows": rows,
        "today": today,
        "weekdays": ["一", "二", "三", "四", "五", "六", "日"],
        "prev_y": prev_y, "prev_m": prev_m,
        "next_y": next_y, "next_m": next_m,
        "year_gz": year_ganzhi(gz_year_for_date(date(year, month, 1))),
    }
    return render(request, "blog/calendar.html", context)


@csrf_exempt
@require_http_methods(["GET"])
def calendar_convert_api(request):
    """农历/公历转换 API"""
    try:
        year = int(request.GET.get("year", 0))
        month = int(request.GET.get("month", 0))
        day = int(request.GET.get("day", 0))
        if not (year and month and day):
            return JsonResponse({"success": False, "error": "请提供完整的年月日"}, status=400)
        d = date(year, month, day)
        lunar = to_lunar(d)
        y_s, d_b = day_ganzhi(d)
        jc = jianchu(d)
        return JsonResponse({
            "success": True,
            "solar": d.strftime("%Y年%m月%d日"),
            "lunar": f"{lunar['year_gz']}年 {lunar['month_str']}{lunar['day_str']}",
            "ganzhi": f"年:{year_ganzhi(gz_year_for_date(d))} 月:{month_ganzhi(d.year, d)} 日:{STEMS[y_s]}{BRANCHES[d_b]}",
            "jianchu": jc,
            "holiday": SOLAR_HOLIDAYS.get((d.month, d.day)) or find_traditional_holiday(d) or "无",
        })
    except Exception as e:
        return JsonResponse({"success": False, "error": f"日期无效或超出农历范围(1900-2100): {str(e)}"}, status=400)


def calendar_ics(request):
    """ICS 日历订阅下载"""
    year = date.today().year
    data = build_ics(year) + build_ics(year + 1, "万年历(次年)")
    response = HttpResponse(data, content_type="text/calendar")
    response["Content-Disposition"] = 'attachment; filename="calendar.ics"'
    return response
