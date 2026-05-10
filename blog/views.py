from django.views.generic import DetailView, ListView
from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.http import require_http_methods
from django.utils.text import slugify
from django.views.decorators.csrf import csrf_exempt
import json
import os
from dotenv import load_dotenv

from .models import Post, Category, Script
from .chat_agent import chat_agent_stream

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


# ==================== 聊天 Agent ====================

def chat_page(request):
    """聊天页面"""
    available_models = os.getenv("AVAILABLE_MODELS", "qwen3.5-plus,glm-5,deepseek-v4-flash,kimi-k2.6,MiniMax-M2.5").split(",")
    default_model = os.getenv("DEFAULT_MODEL", "qwen3.5-plus")
    
    context = {
        "categories": Category.objects.all(),
        "available_models": [m.strip() for m in available_models if m.strip()],
        "default_model": default_model,
    }
    return render(request, "blog/chat.html", context)


@csrf_exempt
@require_http_methods(["POST"])
def chat_api(request):
    """聊天 API - 流式输出 (LangChain 版本)"""
    try:
        data = json.loads(request.body)
        messages = data.get("messages", [])
        user_input = data.get("input", "")
        model = data.get("model", os.getenv("DEFAULT_MODEL", "qwen3.5-plus"))
        enable_thinking = data.get("enable_thinking", False)
        enable_search = data.get("enable_search", False)

        if not user_input and not messages:
            return JsonResponse({"success": False, "error": "输入不能为空"}, status=400)

        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            return JsonResponse({"success": False, "error": "请配置 DASHSCOPE_API_KEY 环境变量"}, status=500)

        def generate():
            try:
                for content in chat_agent_stream(messages, user_input, model, enable_thinking, enable_search):
                    yield f"data: {{\"content\": {json.dumps(content)}, \"model\": \"{model}\"}}\n\n"
                yield f"data: {{\"done\": true, \"model\": \"{model}\"}}\n\n"
            except Exception as e:
                yield f"data: {{\"error\": {json.dumps(str(e))}}}\n\n"

        return StreamingHttpResponse(
            generate(),
            content_type='text/event-stream',
            headers={'Cache-Control': 'no-cache'}
        )
            
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)
