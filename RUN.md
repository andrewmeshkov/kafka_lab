# Запуск

Для нового опыта нужна чистая копия проекта, Python 3.13, Docker Compose и исходный Iceberg_Java_Tables.zip из [лабы №6](https://github.com/andrewmeshkov/iceberg_lab). Положите ZIP рядом с prepare.py. Его копия есть и в отдельном архиве Kafka_Java_Iceberg.zip. Не переносите в новый запуск готовую таблицу ответов. Топики должны быть пустыми и создаваться впервые.

Команды для Bash из корня проекта. Замеры и выгрузки заменятся, поэтому сохраните исходный проект отдельно.

~~~sh
python -m pip install -r requirements.txt
docker compose up -d
python prepare.py > logs/prepare.txt
# Когда брокер запустится
python common.py > logs/topics.txt
python -u backend.py
~~~

В другом терминале из того же каталога выполните команды ниже. Сервис на порту 18707 должен продолжать работать.

~~~sh
python bench.py > logs/bench.txt
python -u test_stream.py > logs/experiment.txt 2>&1
python export.py > logs/export.txt
python metrics.py > logs/metrics.txt
python check.py
~~~

test_stream.py запускает три процесса и сам останавливает decision.py после 75 ответов на 120 секунд. При желании во время работы проверьте лаг из каталога bin дистрибутива Kafka.

~~~sh
./kafka-consumer-groups.sh --bootstrap-server 127.0.0.1:19092 --describe --group decision-java7
~~~

В моём запуске Docker работал в локальной Linux VM с сетью host (команда в logs/docker-run.txt). В Compose для обычного Docker проброшен только локальный порт 19092. Снимки состояния группы получены через класс ConsumerGroupCommand из утилит Kafka. Для завершения остановите backend через Ctrl+C. После выгрузки можно выполнить docker compose down. Топики хранятся внутри контейнера.

## Проверка без Kafka

Распакуйте Kafka_Java_Iceberg.zip отдельно, установите зависимости из requirements.txt и запустите python check.py из папки с catalog.db. Для сборки отчёта запустите tectonic main.tex из report.

В журнале первого опыта есть RuntimeError. Монитор проверил код выхода принудительно остановленного процесса. Приёмник продолжил работать. Замеры и перезапуск продолжил через resume.py без повторной отправки. first_run.py сохраняет исходный вариант теста. Для нового опыта используется исправленный test_stream.py.
