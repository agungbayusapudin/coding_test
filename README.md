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
├── main.py                 # Aplikasi utama dan semua module
├── test_main.py           # Unit tests
├── README.md              # Dokumentasi ini
└── docs/
    └── spec/
        └── spec.md        # Requirement refactoring
```

### Mengapa Tidak Dipisah ke Multiple Files?

Keputusan untuk menjaga semua module dalam satu file `main.py` didasarkan pada:

| Kriteria | Status | Alasan |
|----------|--------|--------|
| **Code Size** | ✅ Optimal | 115 LOC well under 300-500 line threshold |
| **Coupling** | ✅ Low | Classes sudah modular dengan clear boundaries |
| **Reusability** | ❌ N/A | Tidak ada rencana reuse di project lain |
| **Team Size** | ✅ Small | Solo/kecil team, tidak butuh file isolation |
| **Complexity** | ✅ Low | Logic straightforward, mudah diikuti dalam satu file |
| **Import Management** | ✅ Simple | Tidak perlu circular import handling |
| **Maintenance** | ✅ Easier | Single file = one place to look |

**Prinsip YAGNI (You Aren't Gonna Need It):**
- Split ke 6 files (models.py, actions.py, executor.py, quota.py, scheduler.py, etc) menambah:
  - Overhead: 6 files untuk 115 LOC
  - Kompleksitas import tanpa value
  - Surface area untuk bugs
  
**Kapan akan dipertimbangkan split ke multiple files:**
1. File size > 300-500 LOC
2. High coupling antar modules
3. Reuse di project lain membutuhkan module isolation
4. Team besar perlu clear ownership per file
5. Performance critical dengan lazy loading requirement

Untuk skala saat ini, **satu file adalah keputusan yang optimal** untuk maintainability dan simplicity.

## Arsitektur & Design

### Class Diagram

```
┌─────────────────────────────────────────────────────┐
│                    Scheduler                         │
│  - run()                                             │
│  - _process_task(task)                               │
└────────────┬────────────────────────────────────────┘
             │
      ┌──────┴──────┬──────────────┐
      │             │              │
      ▼             ▼              ▼
  Task          TaskExecutor   UserQuotaManager
  - user        - execute()    - can_execute()
  - time        - _strategies  - record_execution()
  - action                     - get_usage()
  - target      
                     │
         ┌───────────┼───────────┐
         ▼           ▼           ▼
    SyncAction  BackupAction  DeleteAction
    (Strategy Pattern)
```

### Komponen Utama

#### 1. **Task** (Data Model)
```python
@dataclass
class Task:
    user: str       # User yang menjalankan task
    time: str       # Waktu eksekusi (HH:MM format)
    action: str     # Tipe aksi (sync, backup, delete)
    target: str     # Target path/resource
```

#### 2. **ActionStrategy** (Strategy Pattern)
Abstract base class untuk berbagai jenis action. Implementasi:
- `SyncAction`: Sinkronisasi data
- `BackupAction`: Backup data
- `DeleteAction`: Penghapusan data

#### 3. **TaskExecutor**
Menjalankan task berdasarkan action type menggunakan strategy yang sesuai.

#### 4. **UserQuotaManager**
Mengelola:
- User dan quota mereka
- Tracking eksekusi per user
- Validasi kapasitas eksekusi

#### 5. **Scheduler**
Orchestrator utama yang:
- Memeriksa time matching setiap task
- Validasi quota user
- Trigger task execution
- Log semua event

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
