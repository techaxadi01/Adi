import time

from obsws_python import ReqClient
from config import *

client = ReqClient(
    host=OBS_HOST,
    port=OBS_PORT,
    password=OBS_PASSWORD
)

print("Waiting before starting...")
time.sleep(WAIT_BEFORE_START)

print("Starting recording...")
client.start_record()

print(f"Recording for {RECORDING_DURATION} seconds...")
time.sleep(RECORDING_DURATION)

print("Stopping recording...")
client.stop_record()

print("Done!")