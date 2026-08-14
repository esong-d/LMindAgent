import asyncio

from celery.signals import worker_process_init, worker_process_shutdown
from app.core.log_instance import app_logger



@worker_process_init.connect
def init_worker(**kwargs):
    """Worker 进程初始化时创建数据库连接池."""
    from app.celery_.session import init_engine
    from app.celery_.loop_ import init_loop, get_loop

    init_loop()

    loop = get_loop()
    loop.run_until_complete(init_engine())

    app_logger.info("Worker process initialized")


@worker_process_shutdown.connect
def shutdown_worker(**kwargs):
    """Worker 进程关闭时释放数据库连接池."""

    from app.celery_.session import close_db_engine
    from app.celery_.loop_ import get_loop

    try:
        loop = get_loop()
        if loop and not loop.is_closed():
            loop.run_until_complete(close_db_engine())
            
            # 清理所有待处理任务，避免警告
            pending = asyncio.all_tasks(loop)
            for task in pending:
                task.cancel()
                
            loop.close()
    except Exception as e:
        app_logger.error(f"Worker process shutdown error: {e}")
    app_logger.info("Worker process shutdown, database engine disposed")