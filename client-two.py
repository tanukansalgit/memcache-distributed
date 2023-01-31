from pymemcache.client.base import Client
from _thread import *
import threading
import random

HOST = "127.0.0.1"
PORT = 9889

threads = []

keys = ['some_key_3']*10 + ['some_key_4']*10 + ['hello']*30
print(keys)
random.shuffle(keys)
print(keys)

def getFunction(key):
  client = Client(HOST + ":" + str(PORT))
  result = client.get(key)
  print('result==', result)
  client.close()

for i in range(50):
  t = threading.Thread(target=getFunction, args=(keys[i], ))
  threads.append(t)

for t in threads:
  t.start()

  # for t in threads:
  #   t.join()