"""
Celery 配置
"""
from celery import Celery
from celery.schedules import crontab
import os

# Celery 配置
celery_app = Celery(
    'vuln_notify',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
)

# 自动发现任务
celery_app.autodiscover_tasks(['app.tasks'])

# 定时任务配置
celery_app.conf.beat_schedule = {
    # 每 6 小时同步一次高危漏洞
    'sync-high-severity-vulns': {
        'task': 'app.tasks.sync_vulnerabilities',
        'schedule': crontab(minute='0', hour='*/6'),  # 每 6 小时
        'kwargs': {
            'severity': 'critical',
            'limit': 50
        }
    },
    # 每天凌晨 2 点同步所有新漏洞
    'sync-daily-vulns': {
        'task': 'app.tasks.sync_vulnerabilities',
        'schedule': crontab(minute='0', hour='2'),  # 每天 2:00
        'kwargs': {
            'days_back': 1,
            'limit': 200
        }
    },
    # 每周一早上 8 点检查 CISA KEV 清单
    'check-kev-list': {
        'task': 'app.tasks.sync_kev_list',
        'schedule': crontab(minute='0', hour='8', day_of_week='1'),  # 周一 8:00
    },
    # 每小时处理待发送的通知
    'process-pending-notifications': {
        'task': 'app.tasks.process_notifications',
        'schedule': crontab(minute='0'),  # 每小时
    },
    # 每天凌晨 3 点清理过期数据
    'cleanup-old-data': {
        'task': 'app.tasks.cleanup_old_data',
        'schedule': crontab(minute='0', hour='3'),  # 每天 3:00
        'kwargs': {
            'days': 90  # 清理 90 天前的数据
        }
    }
}

# 时区配置
celery_app.conf.timezone = 'Asia/Shanghai'

# 任务序列化
celery_app.conf.task_serializer = 'json'
celery_app.conf.accept_content = ['json']
celery_app.conf.result_serializer = 'json'
