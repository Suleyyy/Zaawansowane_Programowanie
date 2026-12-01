import pika
import requests
from personDetector import count_people


def callback(ch, method, properties, body):
    job_id, url = body.decode().split(":", 1)

    people = count_people(url)

    with open("wyniki.txt", "a") as f:
        f.write(f"{job_id}:{people}\n")

    ch.basic_ack(delivery_tag=method.delivery_tag)


conn = pika.BlockingConnection(pika.ConnectionParameters(host="localhost", port=8081))
ch = conn.channel()
ch.queue_declare(queue="img_queue")
ch.basic_qos(prefetch_count=1)
ch.basic_consume(queue="img_queue", on_message_callback=callback)
ch.start_consuming()
