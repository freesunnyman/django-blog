from __future__ import annotations

from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField("名称", max_length=100, unique=True)
    slug = models.SlugField("URL标识", max_length=120, unique=True, blank=True)
    description = models.TextField("描述", blank=True)
    created_at = models.DateTimeField("创建时间", default=timezone.now, editable=False)

    class Meta:
        verbose_name = "分类"
        verbose_name_plural = "分类"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or "category"
        super().save(*args, **kwargs)
    
    @property
    def published_posts_count(self):
        return self.posts.filter(published=True).count()


class Post(models.Model):
    class SourceType(models.TextChoices):
        MARKDOWN = "markdown", "Markdown"
        PDF = "pdf", "PDF"

    category = models.ForeignKey(
        Category,
        verbose_name="分类",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posts"
    )
    title = models.CharField("标题", max_length=200)
    slug = models.SlugField("URL标识", max_length=220, unique=True, blank=True)

    source_type = models.CharField(
        "来源类型",
        max_length=20,
        choices=SourceType.choices,
        db_index=True
    )
    source_file = models.FileField("源文件", upload_to="document/")

    content_markdown = models.TextField("Markdown内容", blank=True)
    content_text = models.TextField("文本内容", blank=True)
    content_html = models.TextField("HTML内容", blank=True)

    created_at = models.DateTimeField("创建时间", default=timezone.now, editable=False)
    updated_at = models.DateTimeField("更新时间", auto_now=True)
    published = models.BooleanField("已发布", default=True, db_index=True)

    class Meta:
        verbose_name = "文章"
        verbose_name_plural = "文章"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "post"
            slug = base
            i = 2
            while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{i}"
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)


class Script(models.Model):
    """Python脚本模型"""
    title = models.CharField("脚本名称", max_length=200)
    slug = models.SlugField("URL标识", max_length=220, unique=True, blank=True)
    content = models.TextField("Python代码", default="#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n\n")
    description = models.TextField("描述", blank=True)
    created_at = models.DateTimeField("创建时间", default=timezone.now, editable=False)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "脚本"
        verbose_name_plural = "脚本"
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "script"
            slug = base
            i = 2
            while Script.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{i}"
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)


class DownloadTask(models.Model):
    """下载任务模型"""
    class Status(models.TextChoices):
        PENDING = "pending", "等待中"
        DOWNLOADING = "downloading", "下载中"
        COMPLETED = "completed", "已完成"
        FAILED = "failed", "失败"

    url = models.URLField("下载链接", max_length=500)
    file_name = models.CharField("文件名", max_length=255, blank=True)
    file_path = models.FileField("文件路径", upload_to="downloads/", blank=True, null=True)
    file_size = models.BigIntegerField("文件大小(字节)", null=True, blank=True)
    downloaded_size = models.BigIntegerField("已下载(字节)", default=0)
    status = models.CharField(
        "状态",
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True
    )
    error_message = models.TextField("错误信息", blank=True)
    save_path = models.CharField("保存子目录", max_length=200, blank=True, help_text="例如: software/, images/")
    created_at = models.DateTimeField("创建时间", default=timezone.now, editable=False)
    completed_at = models.DateTimeField("完成时间", null=True, blank=True)

    class Meta:
        verbose_name = "下载任务"
        verbose_name_plural = "下载任务"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.file_name or self.url[:50]}"

    def get_file_extension(self) -> str:
        """获取文件扩展名"""
        import os
        from urllib.parse import urlparse
        
        if self.file_name:
            return os.path.splitext(self.file_name)[1]
        
        parsed = urlparse(self.url)
        return os.path.splitext(os.path.basename(parsed.path))[1]

    def get_default_filename(self) -> str:
        """从URL获取默认文件名"""
        from urllib.parse import urlparse
        import os
        
        parsed = urlparse(self.url)
        filename = os.path.basename(parsed.path)
        if not filename or '.' not in filename:
            filename = f"download_{self.id or 'unknown'}{self.get_file_extension() or '.bin'}"
        return filename


class ChatSession(models.Model):
    """聊天会话"""
    title = models.CharField("会话标题", max_length=200, default="新对话")
    session_id = models.CharField("会话ID", max_length=100, unique=True, db_index=True)
    model_name = models.CharField("使用模型", max_length=100, blank=True)
    created_at = models.DateTimeField("创建时间", default=timezone.now, editable=False)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "聊天会话"
        verbose_name_plural = "聊天会话"
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.session_id[:8]})"

    def save(self, *args, **kwargs):
        if not self.session_id:
            import uuid
            self.session_id = str(uuid.uuid4())
        super().save(*args, **kwargs)


class ChatMessage(models.Model):
    """聊天消息"""
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField("角色", max_length=20, choices=[("user", "用户"), ("assistant", "助手")])
    content = models.TextField("内容")
    created_at = models.DateTimeField("创建时间", default=timezone.now, editable=False)

    class Meta:
        verbose_name = "聊天消息"
        verbose_name_plural = "聊天消息"
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"{self.role}: {self.content[:30]}..."
