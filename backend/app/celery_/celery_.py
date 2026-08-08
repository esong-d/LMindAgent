from celery import Celery

from app.core.config import get_settings
from app.core.log import setup_logger


settings = get_settings()
setup_logger()


celery_app: Celery = Celery(
    "LMindAgent",
    broker=settings.redis_url,
    backend=settings.cache_redis_url,
    include=[
        "app.celery_.tasks.doc_parse",
        "app.celery_.tasks.eval",
    ],
)

celery_app.conf.update(
    result_expires=3600,        # 结果超时配置(单位: 秒)
    task_serializer="json",     # 任务序列化配置
    accept_content=["json"],    # 接受的内容类型
    result_serializer="json",   # 结果序列化配置
    enable_utc=True,                  # 是否使用UTC时间
    timezone="Asia/Shanghai",         # 时区配置
    task_acks_late=True,              # 任务确认延迟
    worker_prefetch_multiplier=1,     # worker预取任务数
    task_reject_on_worker_lost=True,  # 任务在worker丢失时拒绝
    broker_transport_options={
        "visibility_timeout": 60 * 60 * 3,   # 任务可见性超时配置(单位: 秒)
    },
    task_routes={                       # 任务路由配置
        "doc_parse": {"queue": "doc_tasks"},
        "eval_task": {"queue": "eval_tasks"},
    },
    task_time_limit=60 * 60 * 3,       # 任务执行时间限制(单位: 秒),
    task_soft_time_limit=60 * 60 * 2,  # 任务软时间限制(单位: 秒)
    worker_shutdown_timeout=60 * 5,    # worker关闭超时配置(单位: 秒)
)


# 导入信号处理模块，确保在Celery应用启动时初始化数据库连接
import app.celery_.signals

