from pymemcache.client.base import Client

HOST = "127.0.0.1"
PORT = 9889
client = Client((HOST, PORT))

result = client.get('some_key')
print(result)