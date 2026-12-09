-- Employee records 

CREATE TABLE employees (
    id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100)  NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    phone VARCHAR(10),
    department VARCHAR(150),
    manager VARCHAR(200)

);

-- Annual leave_balances 

CREATE TABLE leave_balances(
    employee_id VARCHAR(10) PRIMARY KEY,
    total INT NOT NULL  CHECK(total>=0),
    used INT  NOT NULL CHECK(used>=0 and used<=total),
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);

INSERT INTO employees (id, name, email, phone, department, manager)
VALUES
('E101', 'Aarav Sharma', 'e101@example.com', '0000000001', 'Engineering', 'Priya Mehta'),
('E102', 'Riya Patel', 'e102@example.com', '0000000002', 'Human Resources', 'Rahul Desai'),
('E103', 'Kabir Joshi', 'e103@example.com', '0000000003', 'Finance', 'Neha Kulkarni'),
('E104', 'Ananya Rao', 'e104@example.com', '0000000004', 'IT Support', 'Priya Mehta'),
('E105', 'Ishaan Verma', 'e105@example.com', '0000000005', 'Marketing', 'Rahul Desai'),
('E106', 'Meera Shah', 'e106@example.com', '0000000006', 'Engineering', 'Priya Mehta'),
('E107', 'Arjun Nair', 'e107@example.com', '0000000007', 'Finance', 'Neha Kulkarni'),
('E108', 'Sana Khan', 'e108@example.com', '0000000008', 'IT Support', 'Priya Mehta'),
('E109', 'Dev Malhotra', 'e109@example.com', '0000000009', 'Human Resources', 'Rahul Desai'),
('E110', 'Ira Deshmukh', 'e110@example.com', '0000000010', 'Marketing', 'Rahul Desai');

INSERT INTO leave_balances(employee_id, total, used)
VALUES
('E101', 24, 6),
('E102', 24, 9),
('E103', 24, 12),
('E104', 24, 3),
('E105', 24, 18),
('E106', 24, 10),
('E107', 24, 5),
('E108', 24, 14),
('E109', 24, 7),
('E110', 24, 20);


