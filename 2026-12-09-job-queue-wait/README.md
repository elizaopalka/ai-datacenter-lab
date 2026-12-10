# GPU cluster job queue wait estimator

Shared GPU clusters face a tension: finance wants every node busy, but
researchers want their jobs to start right away. You cannot have both. As
utilization approaches 100%, queue waits do not grow gently; they shoot up.

This script uses the classic **Erlang C (M/M/c) queueing model** to put
numbers on that trade-off. You give it:

- the number of schedulable units (for example 8-GPU nodes)
- how many jobs arrive per hour on average
- how long a job runs on average

It reports utilization, the chance a new job has to wait, and the average
wait. It then scans cluster sizes and finds the smallest one that meets a
target mean wait.

## Run

```bash
python3 queue_wait.py
python3 queue_wait.py --nodes 40 --jobs-per-hour 4 --job-hours 12
python3 queue_wait.py --jobs-per-hour 20 --job-hours 2 --target-wait-min 5
```

## Takeaways

- With the defaults, going from 57 to 51 nodes saves about 10% of hardware
  but takes the mean wait from about 10 minutes to over 4 hours.
- Bigger shared pools can run at higher utilization for the same wait, which
  is one reason organizations consolidate GPU clusters.
- Long jobs make waits longer at the same utilization, since a waiting job
  needs some running job to finish first.

## Limits

The model assumes random (Poisson) arrivals, exponential run times, one node
per job, and first-come-first-served scheduling. Real clusters have multi-node
gang-scheduled jobs, priorities, preemption, and bursty submissions around
deadlines, all of which usually make waits worse than this estimate. Treat
the output as an optimistic baseline. The defaults are rough illustrative
estimates, not measurements from any particular cluster.
