from pymemcache.client.base import Client
from _thread import *
import threading

HOST = "127.0.0.1"
PORT = 9889

threads = []


def setFunction(key, value, noreply):
  client = Client(HOST + ":" + str(PORT))
  print(client.set(key, value, noreply))
  client.close()

for record in [["some_key_3", 'z' * 23, False], ["some_key_4", 'y' * 23, True], ["some_key_42", 'y' * 23, True]]:
    t = threading.Thread(target=setFunction, args=(record[0], record[1], record[2], ))
    t.start()
    threads.append(t)