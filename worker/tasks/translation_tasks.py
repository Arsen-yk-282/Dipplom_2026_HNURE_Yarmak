from worker.celery_app import app

@app.task(name='translate_task')
def translate_task(text: str = '') -> str:
    return text
