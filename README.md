# -State-Aware-Best-Fit-SABF-Scheduling-Algorithm
 
**Algorithm**: State-Aware Best-Fit (SABF)

## Quick Start

### Prerequisites
- Python 3.6+
- ds-server simulator ([Download from Official repo](https://github.com/distsys-MQ/ds-sim))

### Running the Scheduler

1. **Start the ds-server with your desired configuration**:
```bash
./ds-server -n -p 50000 -c <config-file>
```

2. **Run client** (in separate terminal):
```bash
python3 client.py
```


## Configuration

**Default Port**: 50000 

If you need to change the port, modify `PORT` constant in `client.py`:
```python
PORT = 50000  # Change if needed
```

## Algorithm Overview

**State-Aware Best-Fit (SABF)** scheduling algorithm that:

1. **Prioritizes by server state**: idle → active (no queue) → inactive → booting
2. **Minimizes resource waste**: Calculates waste for cores, memory, and disk
3. **Selects best-fit server**: Picks server with lowest waste in highest priority state

### Waste Calculation
```
waste = (cores_unused / cores_total) + 
        (memory_unused / memory_total) + 
        (disk_unused / disk_total)
```

Lower waste = better fit

## Performance Goals

Primary: **Minimize average turnaround time**  
Secondary: Maintain reasonable resource utilization and rental costs

Expected to outperform baseline algorithms (ATL, FF, BF, FC, FAFC) on all three metrics.

## Project Structure
```
.
├── client.py           # Main scheduler implementation
├── README.md          # This file

```

## Testing

Test with different configurations [ds-sim repo](https://github.com/distsys-MQ/ds-sim/tree/master/configs/sample-configs):
```bash
./ds-server -n -p 50000 -c ./configs/ds-sample-config01.xml

./ds-server -n -p 50000 -c ./configs/ds-sample-config02.xml

./ds-server -n -p 50000 -c ./configs/ds-sample-config03.xml

./ds-server -n -p 50000 -c ./configs/ds-sample-config04.xml

```

## Implementation Notes

- **Language**: Python 3
- **Protocol**: Full ds-sim protocol compliance (HELO, AUTH, REDY, GETS, SCHD, QUIT)
- **Data Structures**: Server class for server info, lists for state categorization
- **Timeout**: 2 seconds socket timeout

## Key Classes

### `Server`
Stores server information: type, ID, state, resources, job counts

### `JobScheduler`
Main scheduler with methods:
- `connect()` - TCP connection
- `handshake()` - HELO/AUTH
- `get_capable()` - Query capable servers
- `calculate_waste()` - Compute resource waste
- `find_bf()` - Find best-fit server
- `pick_server()` - State-aware server selection
- `schedule()` - Send SCHD command
- `run()` - Main event loop

## Execution Requirements

- Must compile/run without errors
- Must handle any simulation configuration
- Must complete within time limits (10s for 2000 jobs)
- No debug print statements in final submission

## Troubleshooting

**Connection refused**: Ensure ds-server is running
```bash
ps aux | grep ds-server
```

**Port conflict**: Change port or kill existing process
```bash
lsof -ti:50000 | xargs kill -9
```

## References

- [ds-sim Official Repository](https://github.com/distsys-MQ/ds-sim)
- [ds-sim User Guide](https://github.com/distsys-MQ/ds-sim/blob/master/docs/ds-sim_user-guide.pdf)
- [Sample Configurations](https://github.com/distsys-MQ/ds-sim/tree/master/configs/sample-configs)
- Baseline algorithms: ATL, FF, BF, FC, FAFC


---

**Last Updated**: November 2025
