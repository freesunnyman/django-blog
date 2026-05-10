#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand, CommandError
from blog.models import DownloadTask
from blog.download_service import _download_task


class Command(BaseCommand):
    help = '下载指定ID的下载任务（同步执行，用于测试）'

    def add_arguments(self, parser):
        parser.add_argument('task_id', type=int, help='下载任务ID')

    def handle(self, *args, **options):
        task_id = options['task_id']
        try:
            task = DownloadTask.objects.get(id=task_id)
        except DownloadTask.DoesNotExist:
            raise CommandError(f'下载任务 {task_id} 不存在')

        self.stdout.write(f'开始下载任务: {task.url}')
        _download_task(task_id)
        
        task.refresh_from_db()
        if task.status == DownloadTask.Status.COMPLETED:
            self.stdout.write(self.style.SUCCESS(f'✓ 下载完成: {task.file_path.url}'))
            self.stdout.write(f'  文件名: {task.file_name}')
            self.stdout.write(f'  文件大小: {task.file_size} 字节 ({task.file_size/1024/1024:.1f} MB)')
        else:
            self.stdout.write(self.style.ERROR(f'✗ 下载失败: {task.error_message}'))
