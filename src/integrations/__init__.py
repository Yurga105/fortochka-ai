"""Слой integrations: изоляция внешних партнёрских систем (CPA/CPS-сети).

Правила — как у src/adapters/** (см. .clinerules, правило 2):
  - сетевые вызовы — только httpx из src/infra/http.py;
  - имена вендоров не выходят за пределы слоя; pipeline знает только порты;
  - импорт `src.integrations.*` разрешён только в src/adapters/registry.py,
    src/pipeline/**, src/cli.py, src/main.py и самом слое.
Отличие от adapters: здесь живут интеграции «бизнес-партнёров» (пулы офферов),
а не generic-медиа-вендоры; файлы именуются `<vendor>_provider.py`.
"""
