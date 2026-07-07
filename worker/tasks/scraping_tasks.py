from worker.celery_app import app

@app.task(name='scrape')
def scrape() -> dict:
    return {'status': 'ok'}
