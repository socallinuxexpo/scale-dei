#!/usr/bin/env python3

import sys
import os
import csv
import logging
import argparse
import getpass
import MySQLdb

parser = argparse.ArgumentParser(
    description="Export MySQL query results to CSV"
)

# Database connection options
parser.add_argument("--db-host", help="MySQL database host or Unix socket path")
parser.add_argument("--db-user", help="MySQL database user")
parser.add_argument("--db-pass", help="MySQL database password")
parser.add_argument("--db-database", help="MySQL database name")

parser.add_argument(
    "--directory", default=".", help="Directory to store output files"
)
parser.add_argument(
    "--log-level", default="INFO", help="Set log level (default: INFO)"
)

options = parser.parse_args()

log_level = getattr(logging, options.log_level.upper(), logging.INFO)
logging.basicConfig(
    level=log_level, format="%(asctime)s - %(levelname)s - %(message)s"
)

# If we have any DB settings passed in, we're probably not in prod, ignore
# settings.py
use_settings = not (
    options.db_host or options.db_user or options.db_pass or options.db_database
)

if use_settings:
    try:
        sys.path.append("/var/www/django/scalereg3/scalereg3")
        import settings

        db_info = settings.DATABASES["default"]
    except ImportError as e:
        logging.error("Could not import settings.py: %s", e)
        sys.exit(1)
else:
    # Determine if --db-host is a socket or a hostname
    is_socket = options.db_host and options.db_host.startswith("/")

    db_info = {
        "USER": options.db_user,
        "PASSWORD": options.db_pass,
        "NAME": options.db_database,
    }

    if is_socket:
        db_info["SOCKET"] = options.db_host
    else:
        db_info["HOST"] = options.db_host


# SQL Queries
query_demo_data = """
SELECT
    a.question_id,
    q.text AS question_text,
    a.id AS answer_id,
    a.text AS answer_text,
    COUNT(aa.attendee_id) AS num_attendees
FROM reg23_answer a
JOIN reg23_attendee_answers aa ON a.id = aa.answer_id
JOIN reg23_question q ON a.question_id = q.id
JOIN reg23_attendee att ON aa.attendee_id = att.id
WHERE a.question_id IN (4,5,6,7,8,9,10)
AND att.valid = 1
GROUP BY a.question_id, a.id
ORDER BY a.question_id, num_attendees DESC;
"""

query_totals = """
SELECT badge_type_id, count(*) as count
FROM reg23_attendee
WHERE valid = 1
GROUP BY badge_type_id;
"""


def get_connection():
    """Establish a MySQL connection using MySQLdb."""
    connection_params = {
        "user": db_info["USER"],
        "db": db_info["NAME"],
    }

    password = db_info.get("PASSWORD") or getpass.getpass("MySQL password: ")
    if password:
        connection_params["passwd"] = password

    if db_info.get("SOCKET"):
        connection_params["unix_socket"] = db_info["SOCKET"]
    else:
        connection_params["host"] = db_info["HOST"]

    return MySQLdb.connect(**connection_params)


def execute_query_and_save(cursor, query, filename):
    """Executes a query and saves the results to a CSV file."""
    cursor.execute(query)
    rows = cursor.fetchall()
    column_names = [desc[0] for desc in cursor.description]

    output_path = os.path.join(options.directory, filename)

    with open(output_path, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(column_names)
        for row in rows:
            writer.writerow(row)

    logging.info("Results saved to %s", output_path)


try:
    logging.debug("Connecting to MySQL database...")
    conn = get_connection()
    cursor = conn.cursor()

    execute_query_and_save(cursor, query_demo_data, "demo_data.csv")
    execute_query_and_save(cursor, query_totals, "totals.csv")

except MySQLdb.Error as err:
    logging.error("Database error: %s", err)
finally:
    if "cursor" in locals():
        cursor.close()
    if "conn" in locals():
        conn.close()
    logging.debug("Database connection closed.")
