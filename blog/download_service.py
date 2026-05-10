#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
下载服务 - 处理外部HTTP链接下载
"""
import os
import threading
import requests
from django.core.files.base import ContentFile
from django.utils import timezone
from urllib.parse import urlparse

from .models import DownloadTask


def _download_task(task_id: int):
    """后台下载任务线程函数"""
    task = DownloadTask.objects.get(id=task_id)
    
    try:
        task.status = DownloadTask.Status.DOWNLOADING
        task.save(update_fields=['status'])
        
        # 开始下载 - 设置更长的超时和headers
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        response = requests.get(task.url, stream=True, timeout=60, allow_redirects=True, headers=headers)
        response.raise_for_status()
        
        # 从响应头或URL获取文件名
        if not task.file_name:
            # 尝试从Content-Disposition获取文件名
            content_disposition = response.headers.get('content-disposition', '')
            if 'filename=' in content_disposition.lower():
                import re
                match = re.search(r'filename[*]?=([^;]+)', content_disposition, re.I)
                if match:
                    filename = match.group(1).strip('"\'')
                    # 处理URL编码的文件名
                    if filename.startswith("UTF-8''"):
                        from urllib.parse import unquote
                        filename = unquote(filename[7:])
                    task.file_name = filename
            
            # 如果还是没有，从URL获取
            if not task.file_name:
                task.file_name = task.get_default_filename()
            task.save(update_fields=['file_name'])
        
        # 构建保存路径（FileField的upload_to已经是downloads/，不需要再加）
        save_dir = ""
        if task.save_path:
            save_dir = task.save_path.strip('/')
        
        # 获取文件大小
        total_size = int(response.headers.get('content-length', 0))
        task.file_size = total_size
        task.save(update_fields=['file_size'])
        
        # 下载文件
        file_content = bytearray()
        downloaded = 0
        
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                file_content.extend(chunk)
                downloaded += len(chunk)
                task.downloaded_size = downloaded
                task.save(update_fields=['downloaded_size'])
        
        # 保存文件
        if save_dir:
            file_path = os.path.join(save_dir, task.file_name)
        else:
            file_path = task.file_name
        task.file_path.save(file_path, ContentFile(bytes(file_content)), save=False)
        
        # 更新状态
        task.status = DownloadTask.Status.COMPLETED
        task.completed_at = timezone.now()
        task.save(update_fields=['status', 'completed_at', 'file_path'])
        
    except Exception as e:
        task.status = DownloadTask.Status.FAILED
        task.error_message = str(e)
        task.save(update_fields=['status', 'error_message'])


def start_download(task: DownloadTask) -> None:
    """启动下载任务"""
    # 在后台线程中执行下载
    thread = threading.Thread(target=_download_task, args=(task.id,))
    thread.daemon = True
    thread.start()


def retry_download(task: DownloadTask) -> None:
    """重试下载任务"""
    # 重置状态
    task.status = DownloadTask.Status.PENDING
    task.downloaded_size = 0
    task.error_message = ""
    task.completed_at = None
    task.save(update_fields=['status', 'downloaded_size', 'error_message', 'completed_at'])
    start_download(task)
