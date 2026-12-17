# PulsePort

A lightweight API health and performance monitoring application built with Python.

PulsePort helps developers monitor endpoint availability, identify service failures, track response times, and analyze monitoring history through an interactive desktop dashboard.

## Features

- Monitor multiple HTTP and HTTPS endpoints
- Real-time API health checks
- HTTP status code detection
- Response-time measurement
- Concurrent endpoint monitoring
- Configurable automatic monitoring intervals
- Dynamic latency visualization
- Monitoring history
- CSV report export
- Persistent local data storage
- Modern light-themed interface
- Interactive floating navigation

## Technology Stack

- Python 3
- Tkinter
- urllib
- Concurrent Futures
- JSON
- CSV

No third-party dependencies or paid APIs are required.

## Project Structure

```text
PulsePort/
├── app.py
├── monitor.py
├── test_monitor.py
├── README.md
└── .gitignore
```

## Getting Started

Clone or download the repository.

Open the project folder and run:

```bash
python app.py
```

## Application Navigation

| Page | Function |
|------|----------|
| Overview | Health statistics and latency visualization |
| Endpoints | Add, remove and monitor API endpoints |
| Activity | Inspect monitoring history and export reports |
| Settings | Configure automatic monitoring intervals |

## Testing

Run the automated tests using:

```bash
python -m unittest -v
```

## Real-World Applications

- API availability monitoring
- Software development and debugging
- DevOps monitoring workflows
- Endpoint performance analysis
- Early detection of service failures

## Limitations

PulsePort evaluates HTTP availability and response time. It does not validate application-specific response content.

Monitor only endpoints that you own or are authorized to check.


## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Endpoint Management
![Endpoints](screenshots/endpoints.png)

### Monitoring Activity
![Activity](screenshots/activity.png)

### Settings
![Settings](screenshots/settings.png)

## Author

Mukund B

Built as a practical software engineering portfolio project.