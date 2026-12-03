from dataclasses import dataclass


@dataclass
class DeleteProjectCommand:
    project_id: int
