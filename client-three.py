import concurrent.futures
import time
from pymemcache.client.base import Client
import pandas as pd
import seaborn as sns
import string
import random

keys = ['some_key_3']*10 + ['some_key_4']*10 + ['hello']*30

HOST = "127.0.0.1"
PORT = 9889

def getRandomData():
  letters = string.ascii_lowercase
  data = ''.join(random.choice(letters) for i in range(random.randint(2, 7)))
  return data

def run_query(key,value):
    client = Client(HOST + ":" + str(PORT), default_noreply=False)
    value = client.set(key, 'id')
    client.close()
    return value

def kv_query(r):
    begin = time.time()
    value = run_query(getRandomData(),"v1")
    end = time.time()
    return r,end-begin

def execute(num_requests, workers):
    res = []
    request = list(range(1,num_requests+1))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        begin = time.time()
        results = executor.map(kv_query,request)
        for r in results:
            res.append(r)
        end = time.time()

        total_time = end - begin

    return total_time,res

time_thread,result_thread = execute(1000, 200)
thread_df = pd.DataFrame (result_thread, columns = ['request_number','thread_latency'])
print(thread_df,time_thread)
plot = sns.lineplot( x = thread_df.request_number, y = thread_df.thread_latency)
plot.figure.savefig("out2.png")