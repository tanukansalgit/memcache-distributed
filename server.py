import socket
import json
from _thread import *
import threading
import time
import os

IFACE = "127.0.0.1"
PORT = "9889"
INITIAL_BUFFER_SIZE = 512
SLEEP_TIME = 1
DATA_FILE = "data.json"

END_STRING = "\r\n"

threadLockHandle = threading.Lock()
kvData = {}


Commands = {
  'SET' : "set",
  'GET' : "get"
}

response = {
  "stored" : "STORED",
  "notStored" : "NOT-STORED",
  "end" : "END"
}

def getBinary(data):
  return b"" + data

def recieveData(sock):
  data = b''
  while(1):
    chunk = sock.recv(INITIAL_BUFFER_SIZE)
    data = data+ chunk
    if len(chunk) < INITIAL_BUFFER_SIZE:
        break

  return data.decode()


def getValue(key):
  fileObject = {}
  result = []
  if key in kvData:
    result = kvData[key]
  return result


def setValue(key, value, flag, length):
  threadLockHandle.acquire(True)
  try:
    with open(DATA_FILE, 'w') as filename:
      kvData[key] = [value, flag, length]
      json.dump(kvData, filename)
      filename.close()
  finally:
    print('lock relaeased')
    threadLockHandle.release()


def handleClient(connection, address):
  responseMessage = ""
  dataBytes = recieveData(connection).split("\r\n")

  print(f"got message from {address}")

  keyString = dataBytes[0].split(" ")
  valueString = "".join(dataBytes[1:])

  action = keyString[0]
  key = keyString[1]

  time.sleep(SLEEP_TIME)

  if action == Commands['SET']:
    setValue(key, valueString, keyString[2], keyString[4])
    responseMessage = response["stored"] + END_STRING

  elif action == Commands['GET']:
    val = getValue(key)
    if val and val[0]:
      firstMessage = f"VALUE {key} {val[1]} {val[2]}{END_STRING}"
      secondMessage = f"{val[0]}{END_STRING}"
      sendResponse(firstMessage, connection)
      sendResponse(secondMessage, connection)

    responseMessage = response["end"] + END_STRING

  sendResponse(responseMessage, connection)
  connection.close()
  pass


def sendResponse(response, connection):
  try:
    connection.sendall(response.encode())
  except error:
    print('exception:', error)
    pass



if __name__ == "__main__":
  print("Hello, I am a server")
  #current number of connections
  numberOfConnections = 0
  connectionClose = False

  addrInfo = socket.getaddrinfo(IFACE, PORT)

  socketType = socket.SOCK_STREAM

  with open(DATA_FILE, 'w+') as filename:
    if not os.stat(DATA_FILE).st_size:
       json.dump({}, filename)
       kvData = {}
    else:
      kvData = json.load(filename)
    filename.close()

  #Initialising socket
  connectionSocket = socket.socket(socket.AF_INET, socketType)
  connectionSocket.bind((addrInfo[0][-1][0], addrInfo[0][-1][1]))

  connectionSocket.listen()
  while(1):
    if connectionClose:
        connectionSocket.close()
        break

    connection, address = connectionSocket.accept()
    print(f"connection {numberOfConnections} from {address}")
    numberOfConnections = numberOfConnections + 1

    newThread = threading.Thread(target=handleClient, args=(connection, address))
    newThread.start()




