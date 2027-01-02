# API Contract: Task Export

## Route

- ~~`GET /tasks/export.xls`~~ `GET /tasks/export.csv` returns all tasks of the team, one row for each task

## Responses

- `200` with the file
- `403` when the user is not a member of the team
