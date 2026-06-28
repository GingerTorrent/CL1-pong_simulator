import cl

if __name__ == '__main__':
    spike_count = 0
    with cl.open() as neurons:
        for tick in neurons.loop(ticks_per_second=100, stop_after_seconds=3):
            spike_count += len(tick.analysis.spikes)

    print(f"Detected {spike_count} spikes in 3 seconds (~{spike_count//3}/sec)")