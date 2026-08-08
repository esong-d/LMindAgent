from celery.signals import worker_process_init, worker_process_shutdown
from app.core.log_instance import app_logger



@worker_process_init.connect
def init_worker(**kwargs):
    """Worker 进程初始化时创建数据库连接池."""
    from app.celery_.session import init_db
    from app.celery_.loop_ import init_loop

    init_loop()

    init_db()
    app_logger.info("Worker process initialized")


@worker_process_shutdown.connect
def shutdown_worker(**kwargs):
    """Worker 进程关闭时释放数据库连接池."""

    from app.celery_.session import close_db_engine

    import asyncio
    loop = asyncio.new_event_loop()
    loop.run_until_complete(close_db_engine())
    loop.close()
    app_logger.info("Worker process shutdown, database engine disposed")