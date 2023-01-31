from pymemcache.client.base import Client
from _thread import *
import threading
import random
import string
import time

HOST = "127.0.0.1"
PORT = 9889

threads = []

kvData = {
  "some_key_3" : "Hello World",
  "some_key_4" : "Distributed Systems"
}

def getRandomData():
  letters = string.ascii_lowercase
  data = ''.join(random.choice(letters) for i in range(random.randint(5, 10)))
  return data

def setFunction(key, value):
  client = Client(HOST + ":" + str(PORT), default_noreply=False)
  result = client.set(key, value)
  print(f"response for set {key} {value} = {result}")
  client.close()

start = time.time()
for i in range(10):
  kvData[getRandomData()] = getRandomData()

for data in kvData:
  t = threading.Thread(target=setFunction, args=(data, kvData[data]))
  t.start()
  threads.append(t)

for i in threads:
  i.join()

end = time.time()
print("time taken : ", end-start)