from dataclasses import dataclass


@dataclass
class DeleteAnyProjectsCommand:
    project_ids: list[int]
