from worker.celery_app import app

@app.task(name='index_task')
def index_task() -> dict:
    return {'indexed': True}
