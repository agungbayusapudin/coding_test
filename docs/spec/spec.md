### Refactoring Goals:

#### 1. Refactor into class-based / modular design, including:

- User management & quota control module
- Task data model
- Task executor (extensible)
- Scheduling system (simple implementation is fine)

#### 2. Support the following requirements:

- A single user can have multiple tasks simultaneously
- Task parameters should be configurable (e.g., via dictionary input)
- Task execution must include logging (use logging module)

#### 3. Optional extensions (if time allows):

- Support different action strategies (OOP design)
- Rewrite as an async execution version (optional)



### Constraints:

- The goal of refactoring is to demonstrate your **AI-assisted system design and refactoring ability**
- You may refer to AI suggestions, but must carefully evaluate and verify correctness

---

### Possible Follow-up Questions (Interview Guidance):

- How did you design your prompts to guide AI for refactoring?
- Did you reject any AI-generated suggestions? Why?
- If this system needs to handle tens of thousands of tasks daily, how would you scale the architecture?
- Which parts would you extract into reusable modules for other teams?

---

### Evaluation Criteria:

| Category | Evaluation Focus |
| --- | --- |
| Module & Logic Design | Proper separation of logic and responsibilities |
| Maintainability | Easy to extend, clear naming, structured flow |
| AI Tool Usage | Effectively guides AI instead of blindly relying on it |
| Error Handling & Logging | Uses logging, clear and traceable error messages |

---

### Additional Evaluation Notes:

- Ability to integrate AI-generated code into an existing system
- Prompt accuracy and whether it solves real problems
