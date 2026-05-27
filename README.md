
# Library Management System

A 4th semester Database Systems project that implements the same library management application on two different databases - Oracle SQL for midterm and MongoDB NoSQL for final term.

## Project Structure

```

library-management-system/
│
├── midterm_oracle/          # Oracle SQL version
│   └── library_gui.py
│
├── final_mongodb/           # MongoDB version (migrated)
│   └── library_mongodb_final.py
│
├── sql_scripts/             # Oracle DDL files
│   └── create_tables.sql    # 16 tables normalized to BCNF
│
├── docs/
│   └── JSON_Schema.json     # MongoDB document schema
│
├── Project_Report_Oracle.docx    # Midterm documentation
├── Project_Report_MongoDB.docx   # Final term migration report
└── README.md

```

## What This Application Does

The GUI application has five main functions:
- Insert new library members
- Update book copy status to mark as lost
- Delete pending reservations
- JOIN query showing loans with member and book details
- GROUP BY aggregation showing total loans per member

## Midterm to Final Term Connection

The final term project is a migration of the midterm project. The same Python GUI and buttons work exactly the same way, but the database backend changed from Oracle to MongoDB. The user cannot tell which database is running just by looking at the application.

## How to Run

Install dependencies:
```bash
pip install oracledb pymongo
```

Run Oracle version:

```bash
cd midterm_oracle
python library_gui.py
```

Run MongoDB version:

```bash
cd final_mongodb
python library_mongodb_final.py
```

Database Design

Oracle version has 16 relational tables with foreign key constraints and full normalization to BCNF. MongoDB version uses 5 collections with denormalized embedded documents for faster reads.

Key Learnings

Building a complete database application from scratch, understanding normalization forms, writing optimized SQL queries, learning when SQL vs NoSQL makes sense, and migrating an existing application to a completely different database paradigm.

---

