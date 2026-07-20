from pydantic import BaseModel


from tasks.task import TaskCatalog
from tasks.schema import TaskConfig
from tasks.definition import TaskType


def task_schema():
    return {"tasks": [
        {
            "type": "plan"
        },
        {
            "type": "decompose"
        },
        {
            "type": "write_code",
            "policy": {
                "requires_review": False
            }
        }
    ]}

class Input(BaseModel):
    tasks: list[TaskConfig]


config = Input.model_validate(task_schema())

catalog = TaskCatalog.build_from_config(config.tasks)

for task, definition in catalog.definitions.items():
    print(
        f"type: {task}\ndefinition: {definition.model_dump()}"
    )
    print('\n','-'*30)
