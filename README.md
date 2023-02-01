# memcache-distributed

## OVERVIEW

It is a multi-threaded key-value store application, where multiple users can connect at a time. This application is compatible with the Memcached client, and currently supports get and set functionality.

Information about Memcache : https://memcached.org/about

## DESIGN

### SERVER :
It contains a TCP server, which contains a listen() method indicating a readiness to accept client connection requests, and creates a connection request queue of length backlog to queue incoming connection requests. Once full, additional connection requests are rejected.
Exception handling is also provided in the server for invalid requests and processing.
Once the client connects to the server, the server provides the functionality of storing and retrieving the keys.
Here, the server follows a multi-threaded structure, where each I/O operation is threaded, and concurrency is provided with the help of locks.  Locks are a synchronization technique used to limit access to a resource in an environment where there are many threads of execution. A mutex allows only a single thread to access a resource. This ensures that we do not corrupt or ignore any key-value store.

### PERSISTENT STORAGE :
Here, data is persisted even after the process dies. We are using file storage(data.json) for this function. Here, data is getting  stored in a json file.
We are using a json file for storage of key-value along with the flag and value-length, to provide support for the Memcached client.

### CLIENT-ONE :
It is a Memcached(TCP) client, which connects to the server created. It performs a write(set key-value) operation with a random set of values. It created threads of all the requests and started them together, to observe the concurrent nature of the server. It is used for testing the integrity of the data stored in the concurrent environment.

### CLIENT-TWO :
It is a Memcached(TCP) client, which requests a read( get key ) operation with a defined set of values. It created threads for each request and started them together, to observe the concurrency. It tests the server with values present and not-present in data to check its compatibility with memcached-client.

## PERFORMANCE EVALUATION

### Observation:
To test the concurrency, we have put 100000 client requests together, which resulted in an actively refused error by the server, as it couldn't accept these many connections together at a time.

Later, when the performance was evaluated with 200 concurrent threads with 1000 requests, it behaved differently for the set and get requests in the application. As, for the ‘set’ request, file I/O operations are locked, until released. But in the case of ‘get’ no I/O operation was performed, as it was reading from the in-memory data structure(dictionary).

With the evaluation graphs, my observation is that Response time is directly proportional to number of threads.

### Performance evaluation for memcached set command:
Here, the thread_latency seems to be increasing with an increased number of threads.
![out1](https://user-images.githubusercontent.com/95732659/215923620-d702787e-cb39-4fbf-8a31-528f1ebb85e3.png)


### Performance evaluation for memcached get command:
In case of ‘get’, no I/O operation is performed. It reads data from an in-memory data structure.
![out](https://user-images.githubusercontent.com/95732659/215923610-cfaf99c3-cf11-4072-ac9c-5c74913e255f.png)


## KEY AND VALUE SIZE LIMITS

In the memcached github description, it is stated that the key is maximum of 256 units. When tested with a memcached client and a key longer than it, the client sends “key too long” error.
In the case of a custom client, this is not the limitation for key,  as no specific constraint is provided in the code implementation.

Also, the server/client fails to respond when the value size becomes more than 64K (65535 bytes), due to TCP packet maximum size, as the packet size is restricted by the MTU(Maximum Transmission Unit).

## CONCURRENCY LIMITS

At the server, there are no concurrency limits implemented. But, thread is a single executable unit and due to the default nature, a single thread is executed at a time. When tested with 500 concurrent requests, resulted in an actively refused error by the server.

## INTERESTING TEST CASE

I have tested with multiple concurrent set requests. Without locking the threads, it was over-writing some data. As a result integrity of data was not maintained.
But after applying Locking technique (acquire/release), data was not getting overridden. Persistence was maintained in order.

## CASES NOT HANDLED

Only ‘set’ and ‘get’ requests are handled currently.
We are not here verifying the key provided(as it is mentioned in the problem statement that the key only has plaintext with no special characters and length less than 256 in memcached client documentation). Also, they couldn’t be handled , as the memcached client supports special characters but the problem statement does not allow it. It was a contradiction between two problem sets.

## LIMITATION

This application is not scaled for many concurrent requests. As per testing, it cannot handle more than 240-250 requests.
On average, the current application is taking too much time in processing, as it is looking at a whole data structure and replacing the content of a whole file. This can be reduced by using better implementation techniques. Like: creating a file by the name of the key and storing it with its value. In this way, we can just ask the OS if it exists. That could make the operations very fast.
We are not here verifying the key provided(as it is mentioned in the problem statement that the key only has plaintext with no special characters). Also, they couldn’t be handled , as the memcached client supports special characters but the problem statement does not allow it. It was a contradiction between two problem sets.

## FUTURE IMPROVEMENTS

We can decrease the current latency. In the current application, it is looking at a whole data structure and replacing the content of a whole file. This can be reduced by using better implementation techniques. Like: creating a file by the name of the key and storing it with its value. In this way, we can just ask the OS if it exists. That could make the operations very fast.
We can make the application scalable using multiple techniques.Like: Load balancer with multiple replicas. In this way, we can handle more concurrent requests.
About the situation of contradiction between problem sets about memcached keys format and given problem format, we can implement some way of handling both cases.

