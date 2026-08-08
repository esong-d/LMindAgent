from celery import Task

from app.celery_.celery_ import celery_app

from app.workers.handlers.document_handle import handle_document_task


def _run_async_doc_task(
    *, task_id: str, user_id: int
) -> bool | None:
    """处理文档任务.

    Returns:
        None:  任务正常完成, 消息应 ack
        False: 任务未完成 (已被其他 worker 认领或等待重试)
    """
    from app.celery_.session import init_engine
    from app.celery_.loop_ import get_loop

    loop = get_loop()
    async_session_maker, _ = loop.run_until_complete(
        init_engine()
    )

    return loop.run_until_complete(
            handle_document_task(
                user_id=user_id,
                task_id=task_id,
                session_maker=async_session_maker
            )
        )


@celery_app.task(
    name="doc_parse",
    bind=True,                        # 绑定任务实例，允许访问任务上下文
    autoretry_for=(Exception,),       # 自动重试异常类型
    retry_kwargs={                    # 最大重试次数为 3 次
        "max_retries": 3,
        "countdown": 10,
    }, 
)
def doc_parse(self: Task, user_id: int, task_id: str):
    """处理文档任务.

    Args:
        user_id (int): 用户 id
        task_id (str): 任务 id
    
    Returns:
        dict: 任务处理结果
    """

    res = _run_async_doc_task(user_id=user_id, task_id=task_id)

    if res is False:
        raise self.retry(countdown=10, exc=Exception("Task not completed, retrying..."))

    return {
        "status": "success", 
        "message": "任务处理成功", 
        "user_id": user_id, 
        "task_id": task_id,
        "retry_count": self.request.retries,
    }


