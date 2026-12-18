# group25082026fastapi

test rewritten ha-ha 2


# alembic
- uv run alembic init -t async migrations
- uv run alembic revision --autogenerate -m "product uuid"
- uv run alembic upgrade head
- uv run alembic current
- uv run alembic history
- uv run alembic downgrade -1


\Desktop\group25082026fastapi> cd .\backend\
Desktop\group25082026fastapi\backend> docker build -t kartychak/group25082026fastapiback:0.0.1 .
\Desktop\group25082026fastapi\backend> docker push kartychak/group25082026fastapiback:0.0.1 

- adjust .env

\Desktop\group25082026fastapi> cd .\frontend\
\Desktop\group25082026fastapi\frontend> docker build -t kartychak/group25082026fastapifront:0.0.1 .
Desktop\group25082026fastapi\frontend> docker push kartychak/group25082026fastapifront:0.0.1   