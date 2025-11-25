#!/usr/bin/env python3
# producer.py

from kafka import KafkaProducer
from kafka.errors import KafkaError
import csv
import os
import sys
import json 
import time

KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'kafka:9092')
KAFKA_TOPIC = os.getenv('KAFKA_TOPIC', 'titanic')
CSV_FILE = os.getenv('CSV_FILE', 'titanic.csv')

# Kafka Producer configuration
producer = KafkaProducer(
    bootstrap_servers=[KAFKA_BROKER],
    value_serializer=lambda m: json.dumps(m).encode('utf-8')
)


def produce_events(file, flush_interval=100):
    with open(file, mode='r') as file:
        reader = csv.DictReader(file)
        count = 0
        topic = KAFKA_TOPIC

        for row in reader:
            message = row

            # Asynchronously send a message
            future = producer.send(topic, value=message)
            count += 1

            try:
                # Block for 'synchronous' sends
                record_metadata = future.get(timeout=2)
                print(record_metadata.topic)
                print(record_metadata.partition)
                print(record_metadata.offset)
                print()
            except KafkaError:
                # Decide what to do if produce request failed...
                print('Message delivery failed.')

            # Flush every N messages
            if count % flush_interval == 0:
                producer.flush()
                print(f"Flushed {count} messages")
                print()

    # Final flush to ensure everything is sent
    producer.flush()
    print(f"Finished sending {count} messages")


if __name__ == "__main__":
    # ---- Run producer once ----
    produce_events(CSV_FILE, flush_interval=100)

    # ---- Keep container alive so Deployment doesn't CrashLoop ----
    print("Producer finished. Keeping container alive...")
    while True:
        time.sleep(3600)
