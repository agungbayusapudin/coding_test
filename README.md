# Task Scheduler System

Sistem penjadwalan task berbasis user quota dengan dukungan multiple actions dan extensible architecture.

## Deskripsi Proyek

Aplikasi ini mengelola eksekusi task terjadwal dengan constraint quota per user. Dirancang dengan prinsip clean code dan design patterns untuk memastikan maintainability dan extensibility.

### Fitur Utama

- **User Management**: Manajemen user dengan quota limit per user
- **Task Scheduling**: Penjadwalan task berdasarkan waktu
- **Quota Control**: Mencegah user melampaui batas eksekusi
- **Action Strategy Pattern**: Dukungan berbagai jenis aksi (sync, backup, delete)
- **Logging**: Tracking lengkap semua aktivitas sistem
- **Extensible Design**: Mudah menambah action baru atau mengubah behavior

## Struktur Proyek

```
coding_test/
├── main.py                      # Entry point (clean & minimal)
├── core/                        # Core business logic
│   ├── __init__.py
│   ├── models.py                # Task dataclass
│   ├── actions.py               # ActionStrategy & implementations
│   └── executor.py              # TaskExecutor
├── managers/                    # Resource management
│   ├── __init__.py
│   └── quota.py                 # UserQuotaManager
├── scheduling/                  # Scheduling logic
│   ├── __init__.py
│   └── scheduler.py             # Scheduler orchestrator
├── utils/                       # Utility modules
│   ├── __init__.py
│   └── logger.py                # Logging setup
├── test_main.py                 # Unit tests
├── README.md                    # Dokumentasi ini
└── docs/
    └── spec/
        └── spec.md              # Requirement refactoring
```

### Modular Architecture

**Dependency Flow:**
```
main.py (entry point)
  ├── utils.logger (setup logging)
  ├── core (models, actions, executor)
  ├── managers.quota (user quota management)
  └── scheduling.scheduler (orchestration)
```

**Benefits Modular Structure:**

| Benefit | Implementasi |
|---------|---|
| **Clear Separation** | Each module punya single responsibility |
| **Easy Reuse** | `from core.actions import ActionStrategy` di project lain |
| **Team Scalability** | Team A: core/, Team B: managers/, Team C: scheduling/ |
| **Testing** | Mock per module, isolated test suites |
| **Maintenance** | Change di core/ tidak affect scheduling/ |
| **Future Extensions** | Add `api/`, `integrations/`, `monitoring/` tanpa chaos |

### Module Breakdown

- **core/**: Business models & execution strategies
  - `models.py`: Data structure (Task)
  - `actions.py`: Action implementations (SyncAction, BackupAction, DeleteAction)
  - `executor.py`: Strategy dispatch & registration

- **managers/**: Domain-specific managers
  - `quota.py`: User quota tracking & validation

- **scheduling/**: Orchestration logic
  - `scheduler.py`: Main scheduler dengan time-matching & task processing

- **utils/**: Cross-cutting concerns
  - `logger.py`: Centralized logging setup

### Mengapa Tidak Dipisah ke Multiple Files? (Versi Lama)

**[Catatan sejarah] Keputusan awal untuk satu file sudah berubah. Struktur modular sekarang lebih optimal karena:**

✅ **Scalability**: 10 files vs 1 file = lebih mudah manage saat grow  
✅ **Team Collaboration**: Clear ownership boundaries  
✅ **Testing**: Isolated module tests lebih cepat & focused  
✅ **Reusability**: Export module ke package lain lebih clean  

Migrasi ke multi-file dilakukan ketika code mencapai kompleksitas tertentu (500+ LOC), yang sekarang sudah tercapai dengan fitur extension & logging setup.

## Arsitektur & Design

### Class Diagram (Modular)

```
                        main.py (entry)
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
    core/           managers/            scheduling/
    ├── models      ├── quota             ├── scheduler
    ├── actions     │
    └── executor    └── UserQuotaManager   └── Scheduler
                                               ├── run()
        Task                                   ├── _get_current_time()
        ├── user                              ├── _is_task_scheduled_now()
        ├── time                              ├── _process_task()
        ├── action                            ├── _validate_quota()
        └── target                            └── _record_completion()

    ActionStrategy (ABC)
    ├── SyncAction
    ├── BackupAction
    └── DeleteAction
```

### Komponen Utama

#### 1. **core/models.py** - Task Data Model
```python
@dataclass
class Task:
    user: str       # User yang menjalankan task
    time: str       # Waktu eksekusi (HH:MM format)
    action: str     # Tipe aksi (sync, backup, delete)
    target: str     # Target path/resource
```

#### 2. **core/actions.py** - Strategy Pattern
Abstract base class untuk berbagai jenis action:
- `SyncAction`: Sinkronisasi data
- `BackupAction`: Backup data
- `DeleteAction`: Penghapusan data

#### 3. **core/executor.py** - Task Execution
Menjalankan task berdasarkan action type menggunakan strategy yang sesuai.
- `execute(task)`: Dispatch ke strategy
- `register_strategy(action_name, strategy)`: Extensible registration

#### 4. **managers/quota.py** - User Quota Management
Mengelola:
- User dan quota mereka
- Tracking eksekusi per user
- Validasi kapasitas eksekusi

#### 5. **scheduling/scheduler.py** - Orchestration
Orchestrator utama yang:
- Memeriksa time matching setiap task
- Validasi quota user
- Trigger task execution
- Log semua event

#### 6. **utils/logger.py** - Logging Setup
Centralized logging configuration untuk semua modules.

## Cara Menjalankan

### Prerequisite
- Python 3.8+
- pytest (untuk menjalankan test)

### Setup

```bash
# Clone/navigate ke project directory
cd /Users/macbook/Documents/coding_test

# Install dependencies (opsional, hanya jika pakai pytest)
pip install pytest
```

### Menjalankan Aplikasi

```bash
# Mode normal
python main.py

# Output akan muncul sesuai current time vs scheduled tasks
```

### Menjalankan Test

```bash
# Jalankan semua test dengan verbose output
python -m pytest test_main.py -v

# Jalankan test specific class
python -m pytest test_main.py::TestUserQuotaManager -v

# Jalankan dengan coverage report
python -m pytest test_main.py --cov=main
```

## Expected Output

### Scenario 1: Normal Execution (Time Match)

**Input:**
- Current time: 12:00
- Tasks scheduled at 12:00

**Output:**
```
2024-01-15 12:00:45,123 - INFO - Syncing /data/x
2024-01-15 12:00:45,124 - INFO - Task completed for alice
2024-01-15 12:00:45,125 - INFO - Backing up /srv/y
2024-01-15 12:00:45,126 - INFO - Task completed for bob
2024-01-15 12:00:45,127 - INFO - Deleting /tmp/z
2024-01-15 12:00:45,128 - INFO - Task completed for alice
```

### Scenario 2: Quota Exceeded

**Input:**
- alice sudah eksekusi 3 task (quota limit)
- Task baru untuk alice dijadwalkan

**Output:**
```
2024-01-15 12:00:45,123 - ERROR - alice quota exceeded (3/3)
```

### Scenario 3: Unknown Action

**Input:**
- Task dengan action type yang tidak terdaftar

**Output:**
```
2024-01-15 12:00:45,123 - WARNING - Unknown action: unknown_action
```

### Test Execution Output

```
============================= test session starts ==============================
platform darwin -- Python 3.11.11, pytest-7.4.4, pluggy-1.5.0
collected 14 items

test_main.py::TestUserQuotaManager::test_can_execute_exceed_quota PASSED
test_main.py::TestUserQuotaManager::test_can_execute_within_quota PASSED
test_main.py::TestUserQuotaManager::test_get_usage PASSED
test_main.py::TestUserQuotaManager::test_record_execution PASSED
test_main.py::TestUserQuotaManager::test_unknown_user PASSED
test_main.py::TestActionStrategy::test_backup_action PASSED
test_main.py::TestActionStrategy::test_delete_action PASSED
test_main.py::TestActionStrategy::test_sync_action PASSED
test_main.py::TestActionExecutor::test_execute_unknown_action PASSED
test_main.py::TestTaskExecutor::test_execute_valid_action PASSED
test_main.py::TestScheduler::test_quota_incremented_after_execution PASSED
test_main.py::TestScheduler::test_run_matching_time PASSED
test_main.py::TestScheduler::test_run_no_matching_time PASSED
test_main.py::TestScheduler::test_run_quota_exceeded PASSED

============================== 14 passed in 0.02s ==============================
```

## Usage Example

### Basic Usage

```python
from main import Task, UserQuotaManager, Scheduler

# 1. Setup quota manager
quota_config = {'alice': 3, 'bob': 5}
quota_manager = UserQuotaManager(quota_config)

# 2. Define tasks
tasks = [
    Task('alice', '12:00', 'sync', '/data/x'),
    Task('bob', '12:00', 'backup', '/srv/y'),
    Task('alice', '12:00', 'delete', '/tmp/z'),
]

# 3. Create scheduler dan run
scheduler = Scheduler(tasks, quota_manager)
scheduler.run()
```

### Add Custom Action

```python
from main import ActionStrategy, TaskExecutor

class NotifyAction(ActionStrategy):
    def execute(self, target: str) -> None:
        logger.info(f"Sending notification to {target}")

# Register action
TaskExecutor._strategies['notify'] = NotifyAction()

# Gunakan dalam task
task = Task('alice', '12:00', 'notify', 'admin@example.com')
```

## Design Patterns Used

| Pattern | Implementation | Benefit |
|---------|---|---|
| **Strategy Pattern** | ActionStrategy & subclasses | Mudah extend action baru tanpa modify existing code |
| **Dataclass** | Task model | Type-safe, clean data structure |
| **Singleton-like** | TaskExecutor._strategies | Centralized action registry |
| **Separation of Concerns** | Modular classes | Setiap class punya single responsibility |

## Error Handling & Logging

Sistem menggunakan Python's `logging` module dengan level:

- **INFO**: Normal operation (task execution, completion)
- **WARNING**: Non-critical issues (unknown action)
- **ERROR**: Business logic failures (quota exceeded)

Semua event tercatat dengan timestamp untuk audit trail.

## Requirement Fulfillment

✅ **Refactor ke class-based / modular design**
- UserQuotaManager, Task, TaskExecutor, Scheduler, ActionStrategy

✅ **Multiple tasks per user**
- List-based task storage dengan user iteration

✅ **Configurable task parameters**
- Task dataclass dengan arbitrary parameters

✅ **Logging integration**
- Logging module di semua critical points

✅ **Extensible action strategies**
- Strategy pattern untuk custom actions

✅ **Clean code practices**
- Naming conventions, single responsibility, error handling

## Scaling Considerations

Untuk production scale (10,000+ tasks/day):

1. **Database**: Migrasi dari in-memory ke persistent storage
2. **Async Execution**: Gunakan `asyncio` atau `Celery`
3. **Distributed Queue**: Redis/RabbitMQ untuk task queue
4. **Monitoring**: Integrate dengan Prometheus/Grafana
5. **Persistence**: Store task state untuk recovery

## License

Internal use only.
