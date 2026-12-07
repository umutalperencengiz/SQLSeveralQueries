# -*- coding: utf-8 -*-
"""Build the COM2058 demo database and the site's content data."""
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
DB = os.path.join(DOCS, "assets", "data", "com2058.sqlite")
SEED = os.path.join(DOCS, "assets", "data", "seed.sql")
JS = os.path.join(DOCS, "assets", "js", "content.js")

if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
cur = con.cursor()
cur.executescript("""
PRAGMA foreign_keys = OFF;

CREATE TABLE channels (
  rank INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  type TEXT NOT NULL,
  channel TEXT NOT NULL,
  rating REAL NOT NULL
);
INSERT INTO channels VALUES
 (1,'COLD CASE','Serial','CNBC-E',8.9),
 (2,'SEKSENLER','Serial','TRT 1',7.5),
 (3,'STADYUM','Sport','TRT 1',6.6),
 (4,'ATV ANA HABER','Newscast','ATV',6.5),
 (5,'KANAL D HABER','Newscast','KANAL D',5.2);

CREATE TABLE checks (
  check_id INTEGER PRIMARY KEY,
  payee TEXT NOT NULL,
  amount REAL NOT NULL,
  remarks TEXT
);
INSERT INTO checks VALUES
 (1,'Migros',270.12,'Groceries'),
 (2,'Petrol Ofisi',105.00,'Gas (For Car)'),
 (3,'TCDD',25.00,'Train to Konya'),
 (4,'Turkcell',528.00,'Cellular Phone'),
 (5,'Baskent Elektrik',113.78,'Electricity Bill'),
 (6,'Flo',175.00,'Shoes'),
 (7,'Migros',315.90,'Groceries'),
 (8,'Allianz Sigorta',365.43,'Car Insurance');

CREATE TABLE friends (
  name TEXT PRIMARY KEY,
  state TEXT NOT NULL
);
INSERT INTO friends VALUES
 ('Aylin','CA'),('Burak','CO'),('Ceren','LA'),('Deniz','NY'),('Efe','CA');

CREATE TABLE students (
  student_id INTEGER PRIMARY KEY,
  student_name TEXT NOT NULL,
  gpa REAL NOT NULL,
  age INTEGER NOT NULL
);
INSERT INTO students VALUES
 (17,'Ali K.',3.56,21),
 (11,'Mehmet S.',2.12,18),
 (25,'Ayhan D.',1.78,17),
 (27,'Fatma B.',2.45,17),
 (68,'Fulya K.',2.67,19),
 (62,'Ahmet T.',3.03,20),
 (42,'Yasemin K.',3.48,22),
 (45,'Nilüfer C.',3.12,18),
 (28,'Mehmet R.',2.89,23),
 (36,'Mustafa D.',1.56,18);

CREATE TABLE tablel4 (
  a INTEGER NOT NULL,
  b INTEGER NOT NULL,
  c INTEGER NOT NULL
);
INSERT INTO tablel4 VALUES
 (3,20,12),(3,10,13),(4,30,11),(4,40,10),(4,50,10),(5,20,15);

CREATE TABLE staff (
  name TEXT PRIMARY KEY,
  team TEXT NOT NULL,
  salary INTEGER NOT NULL,
  sickleave INTEGER NOT NULL,
  annualleave INTEGER NOT NULL
);
INSERT INTO staff VALUES
 ('ADAMS','RESEARCH',28000,34,14),
 ('WILKES','MARKETING',35000,40,10),
 ('STOKES','MARKETING',32000,22,27),
 ('MEZA','COLLECTIONS',43000,37,15),
 ('MERRICK','RESEARCH',47000,35,18),
 ('RICHARDSON','MARKETING',34500,21,26),
 ('FURY','COLLECTIONS',35000,27,22),
 ('PRECOURT','PR',41000,23,30);

CREATE TABLE student (
  snum INTEGER PRIMARY KEY,
  sname TEXT NOT NULL,
  major TEXT NOT NULL,
  level TEXT NOT NULL,
  age INTEGER NOT NULL
);
INSERT INTO student VALUES
 (1234,'Ahmet Kartal','History','Senior',21),
 (3456,'Mehmet Sahin','Math','Junior',18),
 (2356,'Hasan Dogan','Statistics','Freshmen',17),
 (3345,'Ali Serce','Comp. Eng.','Sophomore',18),
 (1256,'Murat Baykus','History','Junior',20),
 (9874,'Fatma Seyhan','History','Junior',18),
 (5643,'Emine Ceyhan','Comp. Eng.','Senior',19),
 (5649,'Gulay Sakarya','Comp. Eng.','Senior',20);

CREATE TABLE faculty (
  fid INTEGER PRIMARY KEY,
  fname TEXT NOT NULL,
  deptid INTEGER NOT NULL
);
INSERT INTO faculty VALUES
 (45,'Bugra H.',1298),
 (46,'Demir R.',1317),
 (48,'Semih Z.',1405),
 (41,'Selin C.',2396),
 (47,'Zeynep Z.',2453),
 (49,'Zafer K.',2198);

CREATE TABLE class (
  name TEXT NOT NULL,
  meetsat TEXT NOT NULL,
  room TEXT NOT NULL,
  fid INTEGER NOT NULL,
  PRIMARY KEY (name, meetsat),
  FOREIGN KEY (fid) REFERENCES faculty(fid)
);
INSERT INTO class VALUES
 ('HIS105','Tuesday 10:30','R128',48),
 ('MAT108','Thursday 13:30','R128',48),
 ('MAT107','Friday 14:30','R111',45),
 ('HIS207','Monday 15:30','R111',48),
 ('HIS105','Wednesday 15:30','R345',48),
 ('ENG208','Monday 15:30','R345',46),
 ('MAT101','Wednesday 11:30','R345',45),
 ('ENG205','Friday 10:30','R128',41);

CREATE TABLE enrolled (
  snum INTEGER NOT NULL,
  cname TEXT NOT NULL,
  PRIMARY KEY (snum, cname),
  FOREIGN KEY (snum) REFERENCES student(snum),
  FOREIGN KEY (cname) REFERENCES class(name)
);
INSERT INTO enrolled VALUES
 (1234,'HIS105'),(1234,'HIS207'),(1234,'ENG208'),(1234,'ENG205'),
 (3456,'MAT108'),(3456,'MAT107'),(3456,'MAT101'),
 (2356,'MAT107'),
 (3345,'MAT101'),(3345,'ENG208'),
 (1256,'HIS105'),(1256,'HIS207'),(1256,'MAT101'),(1256,'ENG208'),
 (9874,'HIS207'),(9874,'HIS105'),(9874,'MAT108'),
 (5643,'ENG208'),(5643,'MAT107'),(5643,'ENG205');

CREATE TABLE customer (
  name TEXT PRIMARY KEY,
  address TEXT NOT NULL,
  state TEXT NOT NULL,
  zip TEXT NOT NULL,
  phone TEXT NOT NULL,
  remarks TEXT
);
INSERT INTO customer VALUES
 ('TRUE WHEEL','550 HUSKER','NE','58702','555-4545',NULL),
 ('BIKE SPEC','CPT SHRIVE','LA','45678','555-1234',NULL),
 ('LE SHOPPE','HOMETOWN','KS','54678','555-1278',NULL),
 ('AAA BIKE','10 OLDTOWN','NE','56784','555-3421','JOHN-MGR'),
 ('JACKS BIKE','24 EGLIN','FL','34567','555-2314',NULL);

CREATE TABLE part (
  partnum INTEGER PRIMARY KEY,
  description TEXT NOT NULL,
  price REAL NOT NULL
);
INSERT INTO part VALUES
 (54,'PEDALS',54.25),
 (42,'SEATS',24.50),
 (46,'TIRES',15.25),
 (23,'MOUNTAIN BIKE',350.45),
 (76,'ROAD BIKE',530.00),
 (10,'TANDEM',1200.00);

CREATE TABLE orders (
  orderedon TEXT NOT NULL,
  name TEXT NOT NULL,
  partnum INTEGER NOT NULL,
  quantity INTEGER NOT NULL,
  remarks TEXT,
  PRIMARY KEY (orderedon, name, partnum),
  FOREIGN KEY (name) REFERENCES customer(name),
  FOREIGN KEY (partnum) REFERENCES part(partnum)
);
INSERT INTO orders VALUES
 ('1996-05-15','TRUE WHEEL',23,6,'PAID'),
 ('1996-05-19','TRUE WHEEL',76,3,'PAID'),
 ('1996-09-02','TRUE WHEEL',10,1,'PAID'),
 ('1996-06-30','TRUE WHEEL',42,8,'PAID'),
 ('1996-06-30','BIKE SPEC',54,10,'PAID'),
 ('1996-05-30','BIKE SPEC',10,2,'PAID'),
 ('1996-05-30','BIKE SPEC',23,8,'PAID'),
 ('1996-01-17','BIKE SPEC',76,11,'PAID'),
 ('1996-01-17','LE SHOPPE',76,5,'PAID'),
 ('1996-06-01','LE SHOPPE',10,3,'PAID'),
 ('1996-06-01','AAA BIKE',10,1,'PAID'),
 ('1996-07-01','AAA BIKE',76,4,'PAID'),
 ('1996-07-01','AAA BIKE',46,14,'PAID'),
 ('1996-07-11','JACKS BIKE',76,14,'PAID');

CREATE TABLE employee (
  fname TEXT NOT NULL,
  minit TEXT,
  lname TEXT NOT NULL,
  ssn TEXT PRIMARY KEY,
  bdate TEXT,
  address TEXT,
  sex TEXT,
  salary INTEGER,
  super_ssn TEXT,
  dno INTEGER,
  FOREIGN KEY (super_ssn) REFERENCES employee(ssn),
  FOREIGN KEY (dno) REFERENCES department(dnumber)
);
INSERT INTO employee VALUES
 ('John','B','Smith','123456789','1965-01-09','731 Fondren, Houston, TX','M',30000,'333445555',5),
 ('Franklin','T','Wong','333445555','1955-12-08','638 Voss, Houston, TX','M',40000,'888665555',5),
 ('Alicia','J','Zelaya','999887777','1968-01-19','3321 Castle, Spring, TX','F',25000,'987654321',4),
 ('Jennifer','S','Wallace','987654321','1941-06-20','291 Berry, Bellaire, TX','F',43000,'888665555',4),
 ('Ramesh','K','Narayan','666884444','1962-09-15','975 Fire Oak, Humble, TX','M',38000,'333445555',5),
 ('Joyce','A','English','453453453','1972-07-31','5631 Rice, Houston, TX','F',25000,'333445555',5),
 ('Ahmad','V','Jabbar','987987987','1969-03-29','980 Dallas, Houston, TX','M',25000,'987654321',4),
 ('James','E','Borg','888665555','1937-11-10','450 Stone, Houston, TX','M',55000,NULL,1);

CREATE TABLE department (
  dname TEXT NOT NULL,
  dnumber INTEGER PRIMARY KEY,
  mgr_ssn TEXT,
  mgr_start_date TEXT,
  FOREIGN KEY (mgr_ssn) REFERENCES employee(ssn)
);
INSERT INTO department VALUES
 ('Research',5,'333445555','1988-05-22'),
 ('Administration',4,'987654321','1995-01-01'),
 ('Headquarters',1,'888665555','1981-06-19');

CREATE TABLE dept_locations (
  dnumber INTEGER NOT NULL,
  dlocation TEXT NOT NULL,
  PRIMARY KEY (dnumber, dlocation),
  FOREIGN KEY (dnumber) REFERENCES department(dnumber)
);
INSERT INTO dept_locations VALUES
 (1,'Houston'),(4,'Stafford'),(5,'Bellaire'),(5,'Sugarland'),(5,'Houston');

CREATE TABLE project (
  pname TEXT NOT NULL,
  pnumber INTEGER PRIMARY KEY,
  plocation TEXT,
  dnum INTEGER,
  FOREIGN KEY (dnum) REFERENCES department(dnumber)
);
INSERT INTO project VALUES
 ('ProductX',1,'Bellaire',5),
 ('ProductY',2,'Sugarland',5),
 ('ProductZ',3,'Houston',5),
 ('Computerization',10,'Stafford',4),
 ('Reorganization',20,'Houston',1),
 ('Newbenefits',30,'Stafford',4);

CREATE TABLE works_on (
  essn TEXT NOT NULL,
  pno INTEGER NOT NULL,
  hours REAL,
  PRIMARY KEY (essn, pno),
  FOREIGN KEY (essn) REFERENCES employee(ssn),
  FOREIGN KEY (pno) REFERENCES project(pnumber)
);
INSERT INTO works_on VALUES
 ('123456789',1,32.5),('123456789',2,7.5),
 ('666884444',3,40.0),
 ('453453453',1,20.0),('453453453',2,20.0),
 ('333445555',2,10.0),('333445555',3,10.0),('333445555',10,10.0),('333445555',20,10.0),
 ('999887777',30,30.0),('999887777',10,10.0),
 ('987987987',10,35.0),('987987987',30,5.0),
 ('987654321',30,20.0),('987654321',20,15.0),
 ('888665555',20,NULL);

CREATE TABLE dependent (
  essn TEXT NOT NULL,
  dependent_name TEXT NOT NULL,
  sex TEXT,
  bdate TEXT,
  relationship TEXT,
  PRIMARY KEY (essn, dependent_name),
  FOREIGN KEY (essn) REFERENCES employee(ssn)
);
INSERT INTO dependent VALUES
 ('333445555','Alice','F','1986-04-05','Daughter'),
 ('333445555','Theodore','M','1983-10-25','Son'),
 ('333445555','Joy','F','1958-05-03','Spouse'),
 ('987654321','Abner','M','1942-02-28','Spouse'),
 ('123456789','Michael','M','1988-01-04','Son'),
 ('123456789','Alice','F','1988-12-30','Daughter'),
 ('123456789','Elizabeth','F','1967-05-05','Spouse');
""")
con.commit()

# ---------------------------------------------------------------- queries
Q = []


def q(qid, lab, title, sql, note, kind="example"):
    Q.append({
        "id": qid, "lab": lab, "title": title,
        "sql": sql.strip(), "note": note.strip(), "kind": kind,
    })


q("l1-all", 1, "Print the Channels table",
  """SELECT *
FROM channels
ORDER BY rank;""",
  "The five rows from the handout. In MySQL you would build this table with CREATE TABLE and INSERT; here the data is already loaded so you can query it.", "example")
q("l1-filter", 1, "Filter the newscasts",
  """SELECT name, channel, rating
FROM channels
WHERE type = 'Newscast'
ORDER BY rating DESC;""",
  "WHERE keeps only the Newscast rows; ORDER BY rating DESC puts the higher-rated channel first.", "example")
q("l1-group", 1, "Average rating by type",
  """SELECT type,
       COUNT(*) AS channels,
       ROUND(AVG(rating), 2) AS avg_rating
FROM channels
GROUP BY type
ORDER BY avg_rating DESC;""",
  "GROUP BY collapses the five channels into one row per type. COUNT(*) counts rows in each group; AVG(rating) averages the ratings.", "exercise")

# Lab 2
q("l2-all", 2, "All checks",
  """SELECT *
FROM checks
ORDER BY check_id;""",
  "SELECT * returns every column. The explicit ORDER BY makes the row order predictable.", "example")
q("l2-columns", 2, "Choose and reorder columns",
  """SELECT payee, remarks, amount, check_id
FROM checks;""",
  "The projection can list columns in any order. The result no longer has to follow the table definition.", "example")
q("l2-distinct", 2, "Collapse duplicate pairs",
  """SELECT DISTINCT payee, remarks
FROM checks;""",
  "Migros appears twice with the same remarks, so DISTINCT keeps a single instance. It removes duplicate result rows, not rows from the table.", "example")
q("l2-tcdd", 2, "One payee: TCDD",
  """SELECT amount, check_id
FROM checks
WHERE payee = 'TCDD';""",
  "Text literals use single quotes. This returns the amount and id of the TCDD check only.", "example")
q("l2-arith", 2, "Arithmetic on every row",
  """SELECT payee,
       amount,
       ROUND(amount + 0.15, 2) AS amount_plus_015,
       ROUND(amount / 2, 2) AS half
FROM checks
ORDER BY check_id;""",
  "Expressions are evaluated per row. Aliases rename the computed columns in the result; ROUND keeps the output readable.", "example")
q("l2-like", 2, "Pattern matching with LIKE",
  """SELECT *
FROM checks
WHERE remarks LIKE '%EL%';""",
  "The % wildcard matches any sequence of characters. '%EL%' finds remarks containing EL: Cellular Phone and Electricity Bill.", "example")
q("l2-logical", 2, "Two conditions at once",
  """SELECT payee, amount
FROM checks
WHERE amount <= 150
  AND check_id > 3;""",
  "AND requires both conditions to be true. Only Baskent Elektrik satisfies both amount <= 150 and check_id > 3.", "example")
q("l2-in", 2, "IN instead of a chain of ORs",
  """SELECT *
FROM friends
WHERE state IN ('CA', 'CO', 'LA');""",
  "friends is a small supplementary table for the handout's IN example. IN is shorthand for state = 'CA' OR state = 'CO' OR state = 'LA'.", "example")
q("l2-between", 2, "BETWEEN a range",
  """SELECT *
FROM checks
WHERE amount BETWEEN 25 AND 200;""",
  "BETWEEN is inclusive on both ends: 25.00 <= amount <= 200.00. It is equivalent to two comparisons joined with AND.", "example")
q("l2-order", 2, "Newest check first",
  """SELECT *
FROM checks
ORDER BY check_id DESC;""",
  "DESC reverses the order. Without ORDER BY, SQL does not promise any particular row order.", "example")
q("l2-ex1", 2, "Exercise 1 · M or P payees",
  """SELECT check_id, payee, amount
FROM checks
WHERE payee LIKE 'M%'
   OR payee LIKE 'P%'
ORDER BY check_id;""",
  "Two LIKE patterns are combined with OR. M% matches names starting with M; P% matches names starting with P. Migros appears twice and Petrol Ofisi once.", "exercise")
q("l2-ex2", 2, "Exercise 2 · car expenses",
  """SELECT check_id, payee, amount, remarks
FROM checks
WHERE LOWER(remarks) LIKE '%car%'
ORDER BY check_id;""",
  "LOWER makes the match independent of capitalisation, so both 'Gas (For Car)' and 'Car Insurance' are found.", "exercise")
q("l2-ex3", 2, "Exercise 3 · distinct payees over 200",
  """SELECT DISTINCT payee
FROM checks
WHERE amount > 200
ORDER BY payee;""",
  "Filter first, then remove duplicates. Migros has two checks above 200, but DISTINCT prints it once.", "exercise")
q("l2-ex4", 2, "Exercise 4 · largest amount first",
  """SELECT *
FROM checks
ORDER BY amount DESC;""",
  "ORDER BY amount DESC sorts by the numeric amount, so 528.00 comes before 365.43.", "exercise")
q("l2-ex5", 2, "Exercise 5 · shoes or groceries",
  """SELECT check_id, payee, amount
FROM checks
WHERE remarks IN ('Shoes', 'Groceries')
ORDER BY check_id;""",
  "IN checks membership in a list of exact values. It returns the two Migros grocery checks and the Flo shoes check.", "exercise")

# Lab 3
q("l3-1", 3, "Exercise 1 · names and ages",
  """SELECT student_name, age
FROM students;""",
  "A simple projection: two of the four columns, one row per student.", "exercise")
q("l3-2", 3, "Exercise 2 · GPA above 3.00",
  """SELECT student_name, student_id
FROM students
WHERE gpa > 3.00;""",
  "The comparison is strict: a GPA of exactly 3.00 would not be included.", "exercise")
q("l3-3", 3, "Exercise 3 · average GPA above 2.50",
  """SELECT ROUND(AVG(gpa), 4) AS avg_gpa
FROM students
WHERE gpa > 2.50;""",
  "WHERE filters the rows first; AVG then runs over the six students whose GPA is above 2.50.", "exercise")
q("l3-4", 3, "Exercise 4 · maximum age",
  """SELECT MAX(age) AS max_age
FROM students;""",
  "MAX returns a single value. The oldest student in this dataset is 23.", "exercise")
q("l3-5", 3, "Exercise 5 · average age and GPA",
  """SELECT ROUND(AVG(age), 2) AS avg_age,
       ROUND(AVG(gpa), 2) AS avg_gpa
FROM students;""",
  "Two aggregates in the same SELECT list produce two columns and one row.", "exercise")
q("l3-6", 3, "Exercise 6 · average age for M names",
  """SELECT ROUND(AVG(age), 2) AS avg_age
FROM students
WHERE student_name LIKE 'M%';""",
  "Only Mehmet S., Mehmet R. and Mustafa D. start with M. Their ages average 19.67.", "exercise")
q("l3-7", 3, "Exercise 7 · sort by age, oldest first",
  """SELECT *
FROM students
ORDER BY age DESC;""",
  "ORDER BY changes the presentation order. Ties keep an arbitrary order unless you add a second sort key.", "exercise")

# Lab 4
q("l4-group", 4, "The A/B/C grouping demo",
  """SELECT a, SUM(b) AS sum_b, AVG(b) AS avg_b
FROM tablel4
GROUP BY a;""",
  "One output row per distinct a. The three rows with a = 4 are combined into sum 120 and average 40.", "example")
q("l4-having", 4, "HAVING filters groups",
  """SELECT a, SUM(b) AS sum_b, AVG(b) AS avg_b
FROM tablel4
GROUP BY a
HAVING SUM(b) < 50;""",
  "WHERE cannot see SUM(b) because grouping happens after row filtering. HAVING is evaluated after the groups are formed.", "example")
q("l4-ex1", 4, "Exercise 1 · average salary per team",
  """SELECT team,
       ROUND(AVG(salary), 2) AS avg_salary
FROM staff
GROUP BY team
ORDER BY avg_salary DESC;""",
  "GROUP BY team creates one row per team; AVG(salary) summarises each group.", "exercise")
q("l4-ex2", 4, "Exercise 2 · teams averaging under 39,000",
  """SELECT team,
       ROUND(AVG(salary), 2) AS avg_salary
FROM staff
GROUP BY team
HAVING AVG(salary) < 39000
ORDER BY avg_salary;""",
  "HAVING removes whole groups after aggregation. Collections averages exactly 39,000, so it is not included.", "exercise")
q("l4-ex3", 4, "Exercise 3 · under 25 sick days, by name",
  """SELECT name, salary, sickleave
FROM staff
WHERE sickleave < 25
ORDER BY name;""",
  "This is a row filter, so WHERE is the right clause. ORDER BY name sorts the surviving rows alphabetically.", "exercise")
q("l4-ex4", 4, "Exercise 4 · headcount per team under 30 sick days",
  """SELECT team, COUNT(*) AS people
FROM staff
WHERE sickleave < 30
GROUP BY team
ORDER BY team;""",
  "Filter first (WHERE), then group (GROUP BY), then count within each group. Teams with zero qualifying people simply do not appear.", "exercise")
q("l4-ex5", 4, "Exercise 5 · sick leave exceeds annual leave",
  """SELECT name, sickleave, annualleave
FROM staff
WHERE sickleave > annualleave
ORDER BY name;""",
  "A row-level comparison between two columns. No aggregation is involved.", "exercise")

# Lab 5
q("l5-1", 5, "Exercise 1 · juniors taught by faculty 45",
  """SELECT DISTINCT s.sname
FROM student s
JOIN enrolled e ON e.snum = s.snum
JOIN class c ON c.name = e.cname
WHERE s.level = 'Junior'
  AND c.fid = 45
ORDER BY s.sname;""",
  "Follow the keys: student → enrolled → class. DISTINCT matters because a student can meet the condition through more than one enrollment. Mehmet Sahin and Murat Baykus qualify.", "exercise")
q("l5-2", 5, "Exercise 2 · oldest History major or faculty-45 student",
  """SELECT MAX(s.age) AS oldest_age
FROM student s
WHERE s.major = 'History'
   OR s.snum IN (
       SELECT e.snum
       FROM enrolled e
       JOIN class c ON c.name = e.cname
       WHERE c.fid = 45
   );""",
  "The subquery finds everyone taught by faculty 45; OR widens that set with the History majors. MAX then picks the oldest age in the union.", "exercise")
q("l5-3", 5, "Exercise 3 · R128 or at least three students",
  """SELECT name
FROM class
WHERE room = 'R128'
UNION
SELECT c.name
FROM class c
JOIN enrolled e ON e.cname = c.name
GROUP BY c.name
HAVING COUNT(*) >= 3
ORDER BY name;""",
  "UNION merges the two conditions and removes duplicate class names. The second branch counts enrollments per class name.", "exercise")
q("l5-4", 5, "Exercise 4 · two classes at the same time",
  """SELECT DISTINCT s.sname
FROM enrolled e1
JOIN class c1 ON c1.name = e1.cname
JOIN enrolled e2
  ON e2.snum = e1.snum
 AND e2.cname <> e1.cname
JOIN class c2 ON c2.name = e2.cname
JOIN student s ON s.snum = e1.snum
WHERE c1.meetsat = c2.meetsat
ORDER BY s.sname;""",
  "A self-join on enrolled finds pairs of different classes for the same student; the class join exposes their meeting times. Ahmet Kartal and Murat Baykus both take HIS207 and ENG208 on Monday at 15:30.", "exercise")
q("l5-5", 5, "Exercise 5 · faculty who teach in every room",
  """SELECT f.fname
FROM faculty f
WHERE NOT EXISTS (
    SELECT 1
    FROM class c
    WHERE NOT EXISTS (
        SELECT 1
        FROM class c2
        WHERE c2.fid = f.fid
          AND c2.room = c.room
    )
);""",
  "This is relational division written as a double NOT EXISTS: there is no room for which the faculty member has no class. Semih Z. teaches in R128, R111 and R345.", "exercise")
q("l5-6", 5, "Exercise 6 · combined enrollment under five",
  """SELECT f.fname,
       COUNT(e.snum) AS total_enrollment
FROM faculty f
JOIN class c ON c.fid = f.fid
LEFT JOIN enrolled e ON e.cname = c.name
GROUP BY f.fid, f.fname
HAVING COUNT(e.snum) < 5
ORDER BY f.fname;""",
  "LEFT JOIN keeps classes even when nobody is enrolled, so the count is complete. Selin C. teaches ENG205 (2 enrollments) and Demir R. teaches ENG208 (4), so both fall under five.", "exercise")
q("l5-7", 5, "Exercise 7 · average age per level",
  """SELECT level,
       ROUND(AVG(age), 2) AS avg_age
FROM student
GROUP BY level
ORDER BY level;""",
  "One row per level. No WHERE clause means every student contributes.", "exercise")
q("l5-8", 5, "Exercise 8 · every level except juniors",
  """SELECT level,
       ROUND(AVG(age), 2) AS avg_age
FROM student
WHERE level <> 'Junior'
GROUP BY level
ORDER BY level;""",
  "The filter runs before grouping, so the Junior group never forms.", "exercise")

# Lab 6
q("l6-1", 6, "Question 1 · total money earned",
  """SELECT ROUND(SUM(o.quantity * p.price), 2) AS total_earned
FROM orders o
JOIN part p ON p.partnum = o.partnum;""",
  "Each order line becomes quantity × price; SUM adds those line totals. The result for this data is 33,868.30.", "exercise")
q("l6-2", 6, "Question 2 · sales per customer",
  """SELECT c.name,
       ROUND(SUM(o.quantity * p.price), 2) AS total_spent
FROM customer c
JOIN orders o ON o.name = c.name
JOIN part p ON p.partnum = o.partnum
GROUP BY c.name
ORDER BY total_spent DESC;""",
  "Three tables meet on their keys. Grouping by customer turns the order lines into one revenue row per customer.", "exercise")
q("l6-3", 6, "Question 3 · parts sold by type",
  """SELECT p.description,
       SUM(o.quantity) AS units_sold
FROM orders o
JOIN part p ON p.partnum = o.partnum
GROUP BY p.partnum, p.description
ORDER BY units_sold DESC;""",
  "The description is the part type. Grouping by partnum as well keeps two parts with the same description separate, even though this dataset has none.", "exercise")
q("l6-4", 6, "Question 4 · mountain-bike revenue",
  """SELECT ROUND(SUM(o.quantity * p.price), 2) AS mountain_bike_revenue
FROM orders o
JOIN part p ON p.partnum = o.partnum
WHERE p.description = 'MOUNTAIN BIKE';""",
  "The WHERE clause keeps only mountain-bike order lines before summing. The result is 4,906.30.", "exercise")
q("l6-5", 6, "Question 5 · customer, address, total, part",
  """SELECT c.name,
       c.address,
       ROUND(SUM(o.quantity * p.price), 2) AS total,
       p.description
FROM customer c
JOIN orders o ON o.name = c.name
JOIN part p ON p.partnum = o.partnum
GROUP BY c.name, c.address, p.partnum, p.description
ORDER BY c.name, p.description;""",
  "This reproduces the format of the handout's sample output: one row per customer and part, with the money summed. Grouping by name and address is valid because name is the customer key.", "exercise")
q("l6-6", 6, "Question 6 · the 2 Sep 1996 order",
  """SELECT orderedon, name, partnum, quantity
FROM orders
WHERE orderedon = '1996-09-02';""",
  "Dates are stored as ISO text so equality and ordering both work. This is the single TRUE WHEEL tandem order shown in the lab.", "exercise")

# Lab 8
q("l8-1", 8, "Question 1 · ProductX, department 5, over 10 hours",
  """SELECT e.fname, e.lname
FROM employee e
JOIN works_on w ON w.essn = e.ssn
JOIN project p ON p.pnumber = w.pno
WHERE e.dno = 5
  AND p.pname = 'ProductX'
  AND w.hours > 10
ORDER BY e.lname;""",
  "Relational algebra: π Fname,Lname ( σ Pname='ProductX'(PROJECT) ⨝ σ Hours>10(WORKS_ON) ⨝ σ Dno=5(EMPLOYEE) ). John Smith and Joyce English qualify.", "exercise")
q("l8-2", 8, "Question 2 · employees on every project",
  """SELECT e.fname, e.lname
FROM employee e
WHERE NOT EXISTS (
    SELECT 1
    FROM project p
    WHERE NOT EXISTS (
        SELECT 1
        FROM works_on w
        WHERE w.essn = e.ssn
          AND w.pno = p.pnumber
    )
)""",
  "Relational algebra: π Fname,Lname ( EMPLOYEE ⨝ (π Essn,Pno(WORKS_ON) ÷ π Pnumber(PROJECT)) ). The double NOT EXISTS is division. In this database state nobody works on all six projects, so the result is empty — a correct answer can have zero rows.", "exercise")
q("l8-3", 8, "Question 3 · department name and average salary",
  """SELECT d.dname,
       ROUND(AVG(e.salary), 2) AS avg_salary
FROM department d
JOIN employee e ON e.dno = d.dnumber
GROUP BY d.dnumber, d.dname
ORDER BY avg_salary DESC;""",
  "Relational algebra: Dname γ AVG(Salary) (DEPARTMENT ⨝ Dnumber=Dno EMPLOYEE). Group by the department key and its name, then average the salaries.", "exercise")
q("l8-4", 8, "Question 4 · employees on no project",
  """SELECT e.fname, e.lname
FROM employee e
LEFT JOIN works_on w ON w.essn = e.ssn
WHERE w.essn IS NULL;""",
  "Relational algebra: π Fname,Lname(EMPLOYEE) − π Fname,Lname(EMPLOYEE ⨝ Ssn=Essn WORKS_ON). James Borg has a WORKS_ON row for Reorganization with NULL hours, so he still counts as working on a project; the strict difference is empty.", "exercise")
q("l8-5", 8, "Question 5 · average salary of female employees",
  """SELECT ROUND(AVG(salary), 2) AS avg_female_salary
FROM employee
WHERE sex = 'F';""",
  "Relational algebra: ℱ AVG(Salary) ( σ Sex='F'(EMPLOYEE) ). The filter runs before the aggregate; the result is 31,000.00.", "exercise")

# ---------------------------------------------------------------- labs
LABS = [
    {"id": 1, "kicker": "MySQL basics", "title": "Create it, print it, prove it", "dataset": "channels",
     "summary": "Build the Channels table twice — once in the MySQL command line, once in Workbench — and print the result back. The first lab is about muscle memory: DDL, DML, and reading the table you just made.",
     "points": ["CREATE TABLE fixes the column names and types.", "INSERT adds rows; SELECT prints them back.", "The handout repeats the exercise in Workbench so you can compare the GUI and CLI workflows."],
     "tables": ["channels"],
     "exercises": [
         {"n": 1, "text": "Print all five channels in rank order.", "query": "l1-all"},
         {"n": 2, "text": "Filter the newscasts and rank them by rating.", "query": "l1-filter"},
         {"n": 3, "text": "Summarise the table by channel type.", "query": "l1-group"}]},
    {"id": 2, "kicker": "SELECT · WHERE · LIKE", "title": "The CHECKS table, one clause at a time", "dataset": "checks",
     "summary": "A chequebook becomes a playground for filtering: projections, DISTINCT, arithmetic expressions, comparisons, pattern matching, IN and BETWEEN, then ORDER BY.",
     "points": ["SELECT chooses columns; WHERE chooses rows.", "DISTINCT collapses duplicate result rows, not duplicate source rows.", "LIKE uses % for any sequence of characters; IN is shorthand for a chain of ORs."],
     "tables": ["checks", "friends"],
     "exercises": [
         {"n": 1, "text": "Return CHECK_ID, PAYEE and AMOUNT where PAYEE begins with M or P.", "query": "l2-ex1"},
         {"n": 2, "text": "Return the checks related to car expenses.", "query": "l2-ex2"},
         {"n": 3, "text": "Return each PAYEE once where the check amount is above 200.00.", "query": "l2-ex3"},
         {"n": 4, "text": "Return all checks with the amount in decreasing order.", "query": "l2-ex4"},
         {"n": 5, "text": "Return the checks related to shoes or groceries.", "query": "l2-ex5"}]},
    {"id": 3, "kicker": "COUNT · AVG · MAX", "title": "Aggregate questions, aggregate answers", "dataset": "students",
     "summary": "Ten students, four columns, and seven questions that move from simple projection to aggregates and sorting.",
     "points": ["An aggregate collapses many rows into one value.", "WHERE filters rows before aggregation; HAVING filters groups after it.", "ORDER BY changes presentation order, not the data."],
     "tables": ["students"],
     "exercises": [
         {"n": 1, "text": "Find the names and ages of all students.", "query": "l3-1"},
         {"n": 2, "text": "Find the students with a GPA above 3.00.", "query": "l3-2"},
         {"n": 3, "text": "Find the average GPA of students above 2.50.", "query": "l3-3"},
         {"n": 4, "text": "Find the maximum age.", "query": "l3-4"},
         {"n": 5, "text": "Find the average age and average GPA.", "query": "l3-5"},
         {"n": 6, "text": "Find the average age of students whose name starts with M.", "query": "l3-6"},
         {"n": 7, "text": "Display everyone sorted by age, descending.", "query": "l3-7"}]},
    {"id": 4, "kicker": "GROUP BY · HAVING", "title": "Group by team, filter by group", "dataset": "tablel4",
     "summary": "The A/B/C table shows exactly what grouping does; the staff table turns that into real questions about salaries, teams and sick leave.",
     "points": ["GROUP BY A produces one output row per distinct A.", "HAVING filters after groups exist; WHERE filters before.", "Every selected non-aggregate should be grouped — SQLite is permissive, but be strict."],
     "tables": ["tablel4", "staff"],
     "exercises": [
         {"n": 1, "text": "Show the average salary in each team.", "query": "l4-ex1"},
         {"n": 2, "text": "Find the teams whose average salary is under 39,000.", "query": "l4-ex2"},
         {"n": 3, "text": "Show salary for everyone with fewer than 25 sick days, ordered by name.", "query": "l4-ex3"},
         {"n": 4, "text": "Count people per team with fewer than 30 sick days.", "query": "l4-ex4"},
         {"n": 5, "text": "Find people whose sick leave is greater than their annual leave.", "query": "l4-ex5"}]},
    {"id": 5, "kicker": "Joins · subqueries · division", "title": "A tiny university, joined together", "dataset": "student",
     "summary": "Four tables — Student, Class, Faculty and Enrolled — and eight questions that require combining them. The last few are the interesting ones: set comparison, universal quantification, and relational division.",
     "points": ["Join on the keys the schema gives you: snum, cname and fid.", "IN with a subquery answers 'who is connected to …?'.", "NOT EXISTS … NOT EXISTS expresses 'for all' — relational division."],
     "tables": ["student", "class", "faculty", "enrolled"],
     "exercises": [
         {"n": 1, "text": "Names of all juniors enrolled in a class taught by faculty 45.", "query": "l5-1"},
         {"n": 2, "text": "Age of the oldest student who is a History major or taught by faculty 45.", "query": "l5-2"},
         {"n": 3, "text": "Classes in room R128 or with three or more students enrolled.", "query": "l5-3"},
         {"n": 4, "text": "Students enrolled in two classes that meet at the same time.", "query": "l5-4"},
         {"n": 5, "text": "Faculty members who teach in every room in which some class is taught.", "query": "l5-5"},
         {"n": 6, "text": "Faculty whose combined course enrollment is less than five.", "query": "l5-6"},
         {"n": 7, "text": "For each level, print the level and average age.", "query": "l5-7"},
         {"n": 8, "text": "The same, for all levels except juniors.", "query": "l5-8"}]},
    {"id": 6, "kicker": "Three-table joins · SUM", "title": "Follow the money through a bike shop", "dataset": "customer",
     "summary": "Customers, parts and orders. Every question asks you to multiply quantity by price, group the result, and follow foreign keys across three tables.",
     "points": ["Join orders to parts to turn a quantity into money.", "SUM(quantity * price) is the revenue expression.", "Group by the customer or part you want one row per."],
     "tables": ["customer", "part", "orders"],
     "exercises": [
         {"n": 1, "text": "Find the total amount of money earned.", "query": "l6-1"},
         {"n": 2, "text": "Find the amount of sale to each customer.", "query": "l6-2"},
         {"n": 3, "text": "Find the number of parts sold, for each part type.", "query": "l6-3"},
         {"n": 4, "text": "Find how much money was earned by selling mountain bikes.", "query": "l6-4"},
         {"n": 5, "text": "Reproduce the handout's customer / address / total / description output.", "query": "l6-5"},
         {"n": 6, "text": "Reproduce the single order shown on 2 Sep 1996.", "query": "l6-6"}]},
    {"id": 7, "kicker": "ER modelling · cardinality", "title": "Design first: draw the ER model", "dataset": None,
     "summary": "No SQL this time. Two design briefs — an email system and a college modular programme — plus a model answer for each, expressed as a relational schema you could implement.",
     "points": ["Find entities, then relationships, then cardinalities.", "Multivalued attributes and weak entities need their own tables.", "Subtypes (trial vs paying) can become a discriminator plus constraints."],
     "tables": [],
     "exercises": [
         {"n": 1, "text": "Email system: users, contacts, phone numbers, folders, messages, and trial vs paying accounts."},
         {"n": 2, "text": "College: students, degrees, modules, lecturers, prerequisites, compulsory modules, and results."}],
     "designs": [
         {"title": "Email system",
          "note": "A user owns contacts, folders and messages. A folder may sit inside another folder, so folders reference themselves. An account is either trial or paying — disjoint subtypes.",
          "tables": [
              {"name": "users", "cols": "user_id PK · first_name · last_name · email"},
              {"name": "accounts", "cols": "user_id PK/FK · kind (trial|paying) · expires_on · quota_left · balance"},
              {"name": "contacts", "cols": "contact_id PK · user_id FK · first_name · last_name · email"},
              {"name": "contact_phones", "cols": "contact_id FK · phone_type · phone_number"},
              {"name": "folders", "cols": "folder_id PK · user_id FK · name · parent_folder_id FK"},
              {"name": "messages", "cols": "message_id PK · user_id FK · folder_id FK · to_field · sent_on · subject · body"}],
          "rules": ["Trial and paying accounts are disjoint: expiry/quota only for trial, balance only for paying.", "A message belongs to exactly one user and exactly one folder.", "A contact can have several phone numbers, each with a type."]},
         {"title": "College modular system",
          "note": "Students enrol in modules through a degree programme. Modules have one leader and several teachers; some modules require prerequisites, and some are compulsory for a degree.",
          "tables": [
              {"name": "students", "cols": "student_no PK · name · address · degree_code FK"},
              {"name": "degrees", "cols": "degree_code PK · title"},
              {"name": "modules", "cols": "module_code PK · title · credits · leader_id FK · department_id FK"},
              {"name": "lecturers", "cols": "lecturer_id PK · name · department_id FK"},
              {"name": "module_teaching", "cols": "module_code FK · lecturer_id FK"},
              {"name": "programme_modules", "cols": "degree_code FK · module_code FK · compulsory"},
              {"name": "prerequisites", "cols": "module_code FK · prerequisite_code FK"},
              {"name": "enrolments", "cols": "student_no FK · module_code FK · exam_result"}],
          "rules": ["Many-to-many teaching: a lecturer teaches many modules, a module has many lecturers.", "Prerequisites are a self-relationship on modules.", "Compulsory is an attribute of the degree–module relationship."]}]},
    {"id": 8, "kicker": "COMPANY · algebra to SQL", "title": "Relational algebra in SQL clothing", "dataset": "employee",
     "summary": "The classic Elmasri & Navathe COMPANY database. Each relational-algebra question is translated into a runnable SQL query against the Figure 3.6 state.",
     "points": ["Selection σ becomes WHERE; projection π becomes SELECT.", "Join ⋈ becomes JOIN … ON.", "Division ÷ becomes a double NOT EXISTS; set difference − becomes EXCEPT or an anti-join."],
     "tables": ["employee", "department", "works_on", "project", "dependent"],
     "figures": [
         {"src": "assets/img/company-state.png", "alt": "The COMPANY database state from Figure 3.6", "caption": "Figure 3.6 — one possible state for COMPANY."},
         {"src": "assets/img/company-schema.png", "alt": "The COMPANY relational schema with referential integrity arrows from Figure 3.7", "caption": "Figure 3.7 — the COMPANY schema and its foreign keys."}],
     "exercises": [
         {"n": 1, "text": "Names of employees in department 5 who work more than 10 hours on ProductX.", "query": "l8-1"},
         {"n": 2, "text": "Names of employees who work on every project.", "query": "l8-2"},
         {"n": 3, "text": "For each department, its name and the average salary of its employees.", "query": "l8-3"},
         {"n": 4, "text": "Names of employees who do not work on any project.", "query": "l8-4"},
         {"n": 5, "text": "Average salary of all female employees.", "query": "l8-5"}]}
]

TABLES = {
    "channels": {"lab": 1, "label": "Channels", "blurb": "The five TV channels from Lab 1 — the first table you build in MySQL.", "pk": ["rank"], "fks": {}},
    "checks": {"lab": 2, "label": "CHECKS", "blurb": "Eight cheques with payee, amount and remarks. The star of Lab 2.", "pk": ["check_id"], "fks": {}},
    "friends": {"lab": 2, "label": "FRIENDS", "blurb": "A small supplementary table for the handout's IN / OR example. Not part of the CHECKS dataset.", "pk": ["name"], "fks": {}},
    "students": {"lab": 3, "label": "STUDENTS", "blurb": "Ten students with id, name, GPA and age, taken from the Lab 3 table image.", "pk": ["student_id"], "fks": {}},
    "tablel4": {"lab": 4, "label": "TABLEL4", "blurb": "The three-column A/B/C table used to demonstrate GROUP BY and HAVING.", "pk": [], "fks": {}},
    "staff": {"lab": 4, "label": "STAFF", "blurb": "Employee name, team, salary, sick leave and annual leave from Lab 4.", "pk": ["name"], "fks": {}},
    "student": {"lab": 5, "label": "Student", "blurb": "Eight students with number, name, major, level and age.", "pk": ["snum"], "fks": {}},
    "faculty": {"lab": 5, "label": "Faculty", "blurb": "Six instructors with id, name and department id.", "pk": ["fid"], "fks": {}},
    "class": {"lab": 5, "label": "Class", "blurb": "Course sections, their meeting time, room and instructor. HIS105 has two sections.", "pk": ["name", "meetsat"], "fks": {"fid": "faculty.fid"}},
    "enrolled": {"lab": 5, "label": "Enrolled", "blurb": "The many-to-many link between students and class names.", "pk": ["snum", "cname"], "fks": {"snum": "student.snum", "cname": "class.name"}},
    "customer": {"lab": 6, "label": "Customer", "blurb": "Five bike-shop customers. NAME is the primary key.", "pk": ["name"], "fks": {}},
    "part": {"lab": 6, "label": "Part", "blurb": "Six bicycle parts with their price.", "pk": ["partnum"], "fks": {}},
    "orders": {"lab": 6, "label": "Orders", "blurb": "Fourteen order lines: who bought which part, how many, and when.", "pk": ["orderedon", "name", "partnum"], "fks": {"name": "customer.name", "partnum": "part.partnum"}},
    "employee": {"lab": 8, "label": "EMPLOYEE", "blurb": "The eight COMPANY employees from Figure 3.6.", "pk": ["ssn"], "fks": {"super_ssn": "employee.ssn", "dno": "department.dnumber"}},
    "department": {"lab": 8, "label": "DEPARTMENT", "blurb": "Three departments with manager and start date.", "pk": ["dnumber"], "fks": {"mgr_ssn": "employee.ssn"}},
    "dept_locations": {"lab": 8, "label": "DEPT_LOCATIONS", "blurb": "Multivalued department locations — a separate table, as the ER model requires.", "pk": ["dnumber", "dlocation"], "fks": {"dnumber": "department.dnumber"}},
    "project": {"lab": 8, "label": "PROJECT", "blurb": "Six projects, their location and controlling department.", "pk": ["pnumber"], "fks": {"dnum": "department.dnumber"}},
    "works_on": {"lab": 8, "label": "WORKS_ON", "blurb": "Employee-project assignments with hours. One row has NULL hours.", "pk": ["essn", "pno"], "fks": {"essn": "employee.ssn", "pno": "project.pnumber"}},
    "dependent": {"lab": 8, "label": "DEPENDENT", "blurb": "Employees' dependents, keyed by employee and dependent name.", "pk": ["essn", "dependent_name"], "fks": {"essn": "employee.ssn"}},
}

# ---------------------------------------------------------------- validate
failures = []
for item in Q:
    try:
        rows = cur.execute(item["sql"]).fetchall()
        item["_rows"] = len(rows)
    except Exception as exc:
        failures.append((item["id"], str(exc)))
        item["_rows"] = -1

print("queries:", len(Q))
print("failures:", failures if failures else "none")
for item in Q:
    print(f'{item["id"]:10} rows={item["_rows"]:>3}  {item["title"]}')

if failures:
    raise SystemExit("Query validation failed; fix the queries above and rerun.")

for item in Q:
    item.pop("_rows", None)

# ---------------------------------------------------------------- seed.sql
cur.executescript("VACUUM;")
with open(SEED, "w", encoding="utf-8") as fh:
    fh.write("-- COM2058 lab datasets, reconstructed from the original handouts.\n")
    fh.write("-- Generated by tools/generate_data.py; do not edit by hand.\n\n")
    for line in con.iterdump():
        fh.write(line + "\n")
con.commit()
con.close()

with open(JS, "w", encoding="utf-8") as fh:
    fh.write("/* Generated by tools/generate_data.py — edit that script, not this file. */\n")
    fh.write("const SQL_LABS = ")
    fh.write(json.dumps(LABS, ensure_ascii=False, indent=2))
    fh.write(";\n\nconst SQL_QUERIES = ")
    fh.write(json.dumps(Q, ensure_ascii=False, indent=2))
    fh.write(";\n\nconst SQL_TABLES = ")
    fh.write(json.dumps(TABLES, ensure_ascii=False, indent=2))
    fh.write(";\n\nwindow.SQL_CONTENT = { labs: SQL_LABS, queries: SQL_QUERIES, tables: SQL_TABLES };\n")

print("db:", os.path.getsize(DB), "bytes")
print("seed:", os.path.getsize(SEED), "bytes")
print("content.js:", os.path.getsize(JS), "bytes")
