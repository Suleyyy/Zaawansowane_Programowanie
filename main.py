import uuid
from fastapi import FastAPI
import pika

app = FastAPI()


@app.get("/analyze_img")
def analyze_img(url: str):
    job_id = str(uuid.uuid4())
    conn = pika.BlockingConnection(
        pika.ConnectionParameters(host="localhost", port=8081)
    )
    channel = conn.channel()
    channel.queue_declare(queue="img_queue")
    channel.basic_publish(exchange="", routing_key="img_queue", body=f"{job_id}:{url}")
    conn.close()
    return {"id": job_id}


@app.get("/results")
def results(job_id: str):
    with open("wyniki.txt", "r") as f:
        for line in f:
            if line.startswith(f"{job_id}:"):
                _, people = line.strip().split(":")
                return {"id": job_id, "people": int(people)}
    return {"id": job_id, "people": None}
